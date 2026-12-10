"""OCR normalization, chemical equation parsing, and condition extraction."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from vision.condition_parser import parse_reaction_conditions
from vision.easyocr_engine import run_easyocr
from vision.image_preprocessing import preprocess_image_variants

_UNICODE_SUBSCRIPTS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_UNICODE_SUPERSCRIPTS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")


def _fix_formula_token(tok: str) -> str:
    """Fix common OCR glyph confusions (0 vs O) in chemical formula tokens."""
    if tok in ("->", "+"):
        return tok

    t = tok
    if re.fullmatch(r"\d+", t):
        if t == "0":
            return "O"
        if t.startswith("0") and len(t) >= 2:
            return "O" + t[1:]
        m = re.fullmatch(r"(\d+?)0(\d+)", t)
        if m:
            return m.group(1) + "O" + m.group(2)
        return t

    t = re.sub(r"([A-Z][a-z]?\d+)0$", lambda m: m.group(0)[:-1] + "O", t)
    t = re.sub(r"([A-Z])0(\d)", lambda m: m.group(1) + "O" + m.group(2), t)
    t = re.sub(r"([a-z])0([A-Z])", lambda m: m.group(1) + "O" + m.group(2), t)
    return t


def normalize_ocr_text(raw: str) -> str:
    """Normalize subscripts, arrows, whitespace, and 0/O chemical confusions."""
    if not raw:
        return ""

    text = raw.translate(_UNICODE_SUBSCRIPTS).translate(_UNICODE_SUPERSCRIPTS)
    for pat in ["==>", "-->", "=>", "→", "⟶", "⟹", "—>", ">>", "⇌", "<=>"]:
        text = text.replace(pat, " -> ")
    text = re.sub(r"\s*[-~=—]+\s*>\s*", " -> ", text)
    text = re.sub(r"[ \t]+", " ", text).strip()

    tokens = [_fix_formula_token(tok) for tok in text.split()]
    return re.sub(r"[ \t]+", " ", " ".join(tokens)).strip()


def _parse_side(side_str: str) -> list[tuple[int, str]]:
    tokens: list[tuple[int, str]] = []
    for part in re.split(r"\s*\+\s*", side_str.strip()):
        part = part.strip()
        if not part:
            continue
        m = re.match(r"^(\d+)?\s*([A-Z][A-Za-z0-9\[\]\+\-\.\(\)=#]*)$", part)
        if m:
            coeff = int(m.group(1)) if m.group(1) else 1
            formula = m.group(2).strip()
            tokens.append((coeff, formula))
        else:
            m2 = re.match(r"^(\d+)([A-Z][A-Za-z0-9\[\]\+\-\.=]*)$", part)
            if m2:
                tokens.append((int(m2.group(1)), m2.group(2)))
            else:
                # Handle OCR segments where a title/label follows the last formula, e.g. "2H2O Methane Combustion"
                m3 = re.match(r"^(\d+)?\s*([A-Z][A-Za-z0-9\[\]\+\-\.\(\)=#]*\d[A-Za-z0-9\[\]\+\-\.\(\)=#]*)(?:\s+.+)$", part)
                if m3:
                    coeff = int(m3.group(1)) if m3.group(1) else 1
                    tokens.append((coeff, m3.group(2).strip()))
    return tokens


def parse_equation(text: str) -> dict[str, Any] | None:
    """Parse a normalized `A + B -> C + D` equation into reactants and products."""
    arrow_match = re.search(r"\s*->\s*", text)
    if not arrow_match:
        return None

    left = text[: arrow_match.start()].strip()
    right = text[arrow_match.end() :].strip()
    if not left or not right:
        return None

    reactant_tokens = _parse_side(left)
    product_tokens = _parse_side(right)
    if not reactant_tokens or not product_tokens:
        return None

    def fmt_side(side: list[tuple[int, str]]) -> str:
        return " + ".join(f"{c}{f}" if c > 1 else f for c, f in side)

    return {
        "equation": f"{fmt_side(reactant_tokens)} -> {fmt_side(product_tokens)}",
        "reactants": [{"coefficient": c, "formula": f} for c, f in reactant_tokens],
        "products": [{"coefficient": c, "formula": f} for c, f in product_tokens],
    }


def extract_reaction_from_image(path: Path, equation_matcher=None) -> dict[str, Any]:
    """Run EasyOCR across preprocessed image variants and extract equation + conditions."""
    variants = preprocess_image_variants(path)
    if not variants:
        ocr_res = run_easyocr(str(path))
        normalized = normalize_ocr_text(ocr_res["text"])
        parsed = parse_equation(normalized) if normalized else None
        conditions = parse_reaction_conditions(normalized)
        return {
            "ocr_available": ocr_res["available"],
            "raw_text": ocr_res["text"],
            "normalized_text": normalized,
            "confidence": ocr_res["confidence"],
            "segments": ocr_res["segments"],
            "parsed_equation": parsed,
            "parsed_conditions": conditions,
            "best_variant": "raw_file",
            "needs_user_review": (not parsed) or ocr_res["confidence"] < 0.55,
            "error": ocr_res["error"],
        }

    best: dict[str, Any] = {
        "ocr_available": True,
        "raw_text": "",
        "normalized_text": "",
        "confidence": 0.0,
        "segments": [],
        "parsed_equation": None,
        "parsed_conditions": parse_reaction_conditions(""),
        "best_variant": None,
        "needs_user_review": True,
        "error": None,
    }
    best_rank = (-1, -1.0)

    for variant_name, img in variants:
        ocr_res = run_easyocr(img)
        if not ocr_res["available"]:
            best["ocr_available"] = False
            best["error"] = ocr_res["error"]
            break

        raw_text = ocr_res["text"]
        conf = ocr_res["confidence"]
        if not raw_text:
            continue

        normalized = normalize_ocr_text(raw_text)
        parsed = parse_equation(normalized) if normalized else None
        exact_match = bool(equation_matcher and parsed and equation_matcher(normalized, parsed))
        rank = (2 if exact_match else 1 if parsed else 0, conf)

        if rank > best_rank:
            best_rank = rank
            best = {
                "ocr_available": True,
                "raw_text": raw_text,
                "normalized_text": normalized,
                "confidence": conf,
                "segments": ocr_res["segments"],
                "parsed_equation": parsed,
                "parsed_conditions": parse_reaction_conditions(normalized),
                "best_variant": variant_name,
                "needs_user_review": (not parsed) or conf < 0.55,
                "error": None,
            }

        if exact_match and conf >= 0.55:
            break

    return best
