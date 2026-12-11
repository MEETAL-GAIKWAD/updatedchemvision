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
    """Fix common OCR glyph confusions (0/O, I/l, z/2, S/5, B/3) in chemical formula tokens."""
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

    # Whole-token chemical OCR lookalikes (safe against English words)
    t = re.sub(r"^(\d*)HCI$", r"\1HCl", t)
    t = re.sub(r"^(\d*)NaCI$", r"\1NaCl", t)
    t = re.sub(r"^(\d*)CI(\d*)$", r"\1Cl\2", t)
    t = re.sub(r"^(\d*)H[2zZ][oO0]$", r"\1H2O", t)
    t = re.sub(r"^(\d*)H[2zZ][oO0][2zZ]$", r"\1H2O2", t)
    t = re.sub(r"^(\d*)H[zZ]$", r"\1H2", t)
    t = re.sub(r"^(\d*)O[zZ]$", r"\1O2", t)
    t = re.sub(r"^(\d*)N[zZ]$", r"\1N2", t)
    t = re.sub(r"^(\d*)CO[zZ]$", r"\1CO2", t)
    t = re.sub(r"^(\d*)C0$", r"\1CO", t)
    t = re.sub(r"^(\d*)NH[B3]$", r"\1NH3", t)
    t = re.sub(r"^(\d*)CH[B3]([A-Za-z0-9=-]+)$", r"\1CH3\2", t)

    # Carbon-hydrogen formula OCR lookalikes (Z/z->2, S->5, B->3 in uppercase C..H.. tokens)
    t = re.sub(r"C[zZ]H", "C2H", t)
    t = re.sub(r"CBH(\d)", r"C3H\1", t)
    t = re.sub(r"C([2-9])HS(?=[A-Z0-9]|$)", r"C\1H5", t)
    t = re.sub(r"CSH6\b", "C5H6", t)

    # Zero / lowercase-o read instead of oxygen O inside formulas
    t = re.sub(r"([A-Z][a-z]?\d+)[0o]$", lambda m: m.group(1) + "O", t)
    t = re.sub(r"([A-Z][a-z]?\d+)[0o](\d)", lambda m: m.group(1) + "O" + m.group(2), t)
    t = re.sub(r"([A-Z])0(\d)", lambda m: m.group(1) + "O" + m.group(2), t)
    t = re.sub(r"([a-z])0([A-Z])", lambda m: m.group(1) + "O" + m.group(2), t)
    return t


def normalize_ocr_text(raw: str) -> str:
    """Normalize subscripts, arrows, whitespace, and chemical OCR confusions."""
    if not raw:
        return ""

    text = raw.translate(_UNICODE_SUBSCRIPTS).translate(_UNICODE_SUPERSCRIPTS)
    for pat in ["==>", "-->", "=>", "→", "⟶", "⟹", "—>", ">>", "⇌", "<=>", '">']:
        text = text.replace(pat, " -> ")
    text = re.sub(r"\s*[-~=—]+\s*>\s*", " -> ", text)
    # Reattach detached ion charges like "OH -" or "Br -" when not part of an arrow
    text = re.sub(r"\b(OH|Br|Cl|Na|H)\s+([+-])(?=\s+->|\s+\+|\s*$)", r"\1\2", text)
    text = re.sub(r"[ \t]+", " ", text).strip()

    tokens = [_fix_formula_token(tok) for tok in text.split()]
    return re.sub(r"[ \t]+", " ", " ".join(tokens)).strip()


_FORMULA_TOKEN_RE = re.compile(r"^[A-Z][A-Za-z0-9\[\]\+\-\.\(\)=#]*$")


def _is_chemical_formula_token(tok: str) -> bool:
    """Distinguish chemical formula tokens (H2O, Br-, HCl, NaOH) from English words."""
    if not tok or not _FORMULA_TOKEN_RE.match(tok):
        return False
    if any(ch.isdigit() for ch in tok):
        return True
    if tok.endswith(("+", "-")):
        return len(tok) <= 8
    # Digitless formulas like HCl, NaOH, NaCl, HBr, CO have >=2 uppercase element starts
    if re.fullmatch(r"(?:[A-Z][a-z]?)+", tok) and sum(1 for c in tok if c.isupper()) >= 2:
        return True
    return False


def _extract_edge_formula(part: str, *, prefer_trailing: bool) -> tuple[int, str] | None:
    """Extract a chemical formula from an OCR segment containing adjacent title/label text."""
    words = part.split()
    if len(words) < 2:
        return None

    def try_leading() -> tuple[int, str] | None:
        m_lead = re.match(r"^(\d+)?([A-Z][A-Za-z0-9\[\]\+\-\.\(\)=#]*)$", words[0])
        if m_lead and _is_chemical_formula_token(m_lead.group(2)):
            return (int(m_lead.group(1)) if m_lead.group(1) else 1, m_lead.group(2))
        if words[0].isdigit() and len(words) >= 2 and _is_chemical_formula_token(words[1]):
            return (int(words[0]), words[1])
        return None

    def try_trailing() -> tuple[int, str] | None:
        m_trail = re.match(r"^(\d+)?([A-Z][A-Za-z0-9\[\]\+\-\.\(\)=#]*)$", words[-1])
        if m_trail and _is_chemical_formula_token(m_trail.group(2)):
            if m_trail.group(1):
                return (int(m_trail.group(1)), m_trail.group(2))
            if len(words) >= 2 and words[-2].isdigit():
                return (int(words[-2]), m_trail.group(2))
            return (1, m_trail.group(2))
        return None

    order = (try_trailing, try_leading) if prefer_trailing else (try_leading, try_trailing)
    for fn in order:
        res = fn()
        if res is not None:
            return res
    return None


def _parse_side(side_str: str, *, side: str = "left") -> list[tuple[int, str]]:
    tokens: list[tuple[int, str]] = []
    parts = [p.strip() for p in re.split(r"\s*\+\s*", side_str.strip()) if p.strip()]
    for idx, part in enumerate(parts):
        m = re.match(r"^(\d+)?\s*([A-Z][A-Za-z0-9\[\]\+\-\.\(\)=#]*)$", part)
        if m:
            coeff = int(m.group(1)) if m.group(1) else 1
            formula = m.group(2).strip()
            tokens.append((coeff, formula))
            continue
        m2 = re.match(r"^(\d+)([A-Z][A-Za-z0-9\[\]\+\-\.=]*)$", part)
        if m2:
            tokens.append((int(m2.group(1)), m2.group(2)))
            continue
        # Handle OCR segments with adjacent titles/conditions, e.g.
        # "Methane Combustion CH4" (left) or "Br- SN2 Substitution" / "2H2O Methane Combustion" (right)
        prefer_trailing = side == "left" and idx == 0
        edge = _extract_edge_formula(part, prefer_trailing=prefer_trailing)
        if edge is not None:
            tokens.append(edge)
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

    reactant_tokens = _parse_side(left, side="left")
    product_tokens = _parse_side(right, side="right")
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
        exact_match = bool(equation_matcher and equation_matcher(normalized, parsed))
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

        if exact_match and ((parsed is not None and conf >= 0.35) or conf >= 0.50):
            break

    return best
