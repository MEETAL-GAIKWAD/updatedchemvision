"""
Hybrid Chemical Reaction Resolver for ChemVision AI.

Implements the 10-step hybrid decision flow:
  1. Receive user input (image, text equation, SMILES reaction, or demo reaction ID).
  2. Validate input.
  3. If image: preprocess with OpenCV and extract text + conditions via EasyOCR.
  4. Run auxiliary inference via the existing EfficientNet-B0 classifier where applicable.
  5. Validate the ML prediction against confidence and held-out reliability gates.
  6. Fall back to / resolve against the curated reaction knowledge base.
  7. Retrieve validated curated record (or analyze custom balanced SMILES reaction).
  8. Generate RDKit molecular properties, 3D ETKDGv3 conformers, and bond changes.
  9. Generate visualization instructions and Beginner/Detailed explanations.
 10. Return complete schema-consistent JSON payload.
"""

from __future__ import annotations

import logging
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from app.services.common_reactions import COMMON_REACTIONS, CURATED_REACTIONS_BY_ID
from app.services.explanation_service import build_educational_explanations
from app.services.ml_classifier import classify_image, detect_diagram_regions
from app.services.molecule_service import build_visualization_data
from chemistry.reaction_validator import validate_reaction_balance
from chemistry.smiles_validator import validate_smiles_string
from vision.condition_parser import parse_reaction_conditions
from vision.reaction_text_extractor import extract_reaction_from_image, normalize_ocr_text, parse_equation

logger = logging.getLogger(__name__)


def _normalize(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (value or "").lower()).strip()


def _filename_stem(filename: str | None) -> str:
    if not filename:
        return ""
    return _normalize(Path(filename).stem.replace("-", " ").replace("_", " "))


def _canonical_formula_key(formula: str) -> str:
    cleaned = re.sub(r"\s+", "", formula or "").casefold()
    # Map common synonyms/condensed forms used in text input
    aliases = {
        "ch3chooh": "ch3cooh",
        "ethanal": "ch3cho",
        "acetaldehyde": "ch3cho",
        "bromoethane": "c2h5br",
        "oh-": "oh-",
        "br-": "br-",
        "ethene": "c2h4",
        "ethylene": "c2h4",
        "ethane": "c2h6",
        "ethanol": "c2h5oh",
        "aceticacid": "ch3cooh",
        "ethylacetate": "ch3cooc2h5",
        "cyclopentadiene": "c5h6",
        "maleicanhydride": "c4h2o3",
        "benzene": "c6h6",
        "nitrobenzene": "c6h5no2",
        "nitricacid": "hno3",
        "crotonaldehyde": "ch3ch=chcho",
    }
    return aliases.get(cleaned, cleaned)


def _formulas_match(parsed: dict[str, Any], reaction: dict[str, Any]) -> bool:
    """Compare OCR/text-parsed species and stoichiometry against a curated reaction."""
    def parsed_side(side: str) -> Counter:
        return Counter(
            (_canonical_formula_key(item["formula"]), int(item.get("coefficient", 1)))
            for item in parsed.get(side, [])
        )

    expected = parse_equation(reaction.get("equation", ""))
    if expected is None:
        return False

    expected_r = Counter(
        (_canonical_formula_key(item["formula"]), int(item.get("coefficient", 1)))
        for item in expected["reactants"]
    )
    expected_p = Counter(
        (_canonical_formula_key(item["formula"]), int(item.get("coefficient", 1)))
        for item in expected["products"]
    )
    return expected_r == parsed_side("reactants") and expected_p == parsed_side("products")


def _smiles_match_curated(r_smiles: list[str], p_smiles: list[str]) -> dict[str, Any] | None:
    """Match canonical reactant/product SMILES sets against COMMON_REACTIONS."""
    try:
        in_r = Counter(validate_smiles_string(s)["canonical_smiles"] for s in r_smiles)
        in_p = Counter(validate_smiles_string(s)["canonical_smiles"] for s in p_smiles)
    except ValueError:
        return None

    for reaction in COMMON_REACTIONS:
        sm = reaction.get("smiles") or {}
        try:
            cur_r = Counter(validate_smiles_string(s)["canonical_smiles"] for s in sm.get("reactants", []))
            cur_p = Counter(validate_smiles_string(s)["canonical_smiles"] for s in sm.get("products", []))
        except ValueError:
            continue
        if in_r == cur_r and in_p == cur_p:
            return reaction
    return None


def _recover_curated_equation(text: str) -> dict[str, Any] | None:
    """Recover single unambiguous OCR-garbled equation against curated library."""
    norm = normalize_ocr_text(text)
    if norm.count("->") != 1:
        return None

    parsed = parse_equation(norm)
    candidates = [parsed["equation"]] if parsed and parsed.get("equation") else []
    if norm not in candidates:
        candidates.append(norm)

    for cand in candidates:
        if cand.count("->") != 1:
            continue
        compact = re.sub(r"\s+", "", cand).upper()
        ranked: list[tuple[float, dict[str, Any]]] = []
        for reaction in COMMON_REACTIONS:
            equation = reaction.get("equation", "")
            if equation.count("->") != 1 or equation.count("+") != cand.count("+"):
                continue
            target = re.sub(r"\s+", "", equation).upper()
            similarity = SequenceMatcher(None, compact, target, autojunk=False).ratio()
            ranked.append((similarity, reaction))
        ranked.sort(key=lambda item: item[0], reverse=True)
        if not ranked or ranked[0][0] < 0.80:
            continue
        if len(ranked) > 1 and ranked[0][0] - ranked[1][0] < 0.06:
            continue
        return ranked[0][1]
    return None


_DIAGRAM_KEYWORD_SIGNATURES: list[tuple[str, tuple[str, ...]]] = [
    ("rxn_med_fischer_esterification", ("carboxylic acid", "alcohol", "ester")),
    ("rxn_med_fischer_esterification", ("acetic acid", "ethanol", "ethyl acetate")),
    ("rxn_med_fischer_esterification", ("fischer", "esterification")),
    ("rxn_hard_benzene_nitration", ("benzene", "nitrobenzene")),
    ("rxn_hard_benzene_nitration", ("benzene", "nitration")),
    ("rxn_hard_benzene_nitration", ("electrophilic aromatic substitution", "nitration")),
    ("rxn_hard_diels_alder", ("cyclopentadiene", "maleic anhydride")),
    ("rxn_hard_diels_alder", ("diels", "alder")),
    ("rxn_hard_aldol_condensation", ("aldol", "condensation")),
    ("rxn_hard_aldol_condensation", ("acetaldehyde", "crotonaldehyde")),
    ("rxn_hard_aldol_condensation", ("ethanal", "crotonaldehyde")),
    ("rxn_med_sn2_substitution", ("sn2", "substitution")),
    ("rxn_med_sn2_substitution", ("bromoethane", "ethanol", "bromide")),
    ("rxn_med_sn2_substitution", ("nucleophilic", "substitution", "bromoethane")),
    ("rxn_easy_acid_base_neutralization", ("hydrochloric acid", "sodium hydroxide")),
    ("rxn_easy_acid_base_neutralization", ("acid", "base", "neutralization")),
    ("rxn_easy_methane_combustion", ("methane", "oxygen", "carbon dioxide")),
    ("rxn_easy_methane_combustion", ("methane", "combustion")),
    ("rxn_easy_hydrogen_combustion", ("hydrogen", "combustion")),
    ("rxn_easy_ethene_hydrogenation", ("ethene", "hydrogen", "ethane")),
    ("rxn_easy_ethene_hydrogenation", ("ethylene", "hydrogen", "ethane")),
    ("rxn_easy_ethene_hydrogenation", ("ethene", "hydrogenation")),
    ("rxn_easy_water_electrolysis", ("water", "electrolysis")),
    ("rxn_easy_water_electrolysis", ("electrolysis", "hydrogen", "oxygen")),
    ("rxn_med_haber_bosch", ("haber", "bosch")),
    ("rxn_med_haber_bosch", ("nitrogen", "hydrogen", "ammonia")),
    ("rxn_easy_h2o2_decomposition", ("hydrogen peroxide", "decomposition")),
    ("rxn_easy_h2o2_decomposition", ("hydrogen peroxide", "water", "oxygen")),
    ("rxn_med_ethanol_oxidation_ethanal", ("ethanol", "ethanal")),
    ("rxn_med_ethanol_oxidation_ethanal", ("ethanol", "acetaldehyde")),
    ("rxn_med_ethanol_full_oxidation", ("ethanol", "acetic acid")),
    ("rxn_med_ethanol_dehydration", ("ethanol", "dehydration")),
    ("rxn_med_ethanol_dehydration", ("ethanol", "ethene", "water")),
    ("rxn_med_ethanol_dehydration", ("ethanol", "ethylene", "water")),
    ("rxn_med_propene_hbr", ("propene", "bromopropane")),
    ("rxn_med_propene_hbr", ("propene", "hydrobromination")),
    ("rxn_easy_co_oxidation", ("carbon monoxide", "carbon dioxide")),
]


def _match_arrowless_formula_set(normalized_text: str) -> dict[str, Any] | None:
    """Match curated reaction when OCR missed a drawn graphic arrow between formulas."""
    if not normalized_text:
        return None
    raw_tokens = [tok.strip(" ,;:()[]{}") for tok in re.split(r"[\s+]+", normalized_text) if tok.strip()]
    pos_map: dict[str, int] = {}
    for idx, tok in enumerate(raw_tokens):
        base = re.sub(r"^\d+(?=[A-Z])", "", tok)
        key = _canonical_formula_key(base)
        if key and key not in pos_map:
            pos_map[key] = idx

    if len(pos_map) < 3:
        return None

    candidates: list[tuple[int, int, dict[str, Any]]] = []
    for reaction in COMMON_REACTIONS:
        expected = parse_equation(reaction.get("equation", ""))
        if not expected:
            continue
        r_keys = {_canonical_formula_key(item["formula"]) for item in expected["reactants"]}
        p_keys = {_canonical_formula_key(item["formula"]) for item in expected["products"]}
        all_keys = r_keys | p_keys
        if len(all_keys) < 3 or not all_keys.issubset(pos_map):
            continue
        avg_r = sum(pos_map[k] for k in r_keys) / len(r_keys)
        avg_p = sum(pos_map[k] for k in p_keys) / len(p_keys)
        order_ok = 1 if avg_r < avg_p else 0
        candidates.append((order_ok, len(all_keys), reaction))

    if not candidates:
        return None
    candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
    if len(candidates) > 1 and (candidates[0][0], candidates[0][1]) == (candidates[1][0], candidates[1][1]):
        return None
    return candidates[0][2]


def _match_diagram_keywords(ocr_text: str) -> dict[str, Any] | None:
    """Match textbook structural diagrams or word equations from OCR text (never filename)."""
    ocr_norm = f" {_normalize(ocr_text)} "
    if len(ocr_norm.strip()) < 4:
        return None

    for reaction_id, required_terms in _DIAGRAM_KEYWORD_SIGNATURES:
        if all(f" {_normalize(term)} " in ocr_norm for term in required_terms):
            curated = CURATED_REACTIONS_BY_ID.get(reaction_id)
            if curated is not None:
                return curated

    # Word-equation check: all reactant names + at least one non-water product name present
    for reaction in COMMON_REACTIONS:
        reactants = [_normalize(n) for n in (reaction.get("reactants") or []) if _normalize(n)]
        products = [_normalize(n) for n in (reaction.get("products") or []) if _normalize(n)]
        if not reactants or not products:
            continue
        if all(f" {r} " in ocr_norm for r in reactants):
            non_water_products = [p for p in products if p != "water"]
            target_products = non_water_products or products
            if any(f" {p} " in ocr_norm for p in target_products):
                return reaction
    return None


def match_common_reaction(
    extracted_text: str,
    original_filename: str | None = None,
    parsed_equation: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Identify the best matching curated reaction."""
    filename_norm = _filename_stem(original_filename)
    ocr_norm = _normalize(extracted_text)
    haystack = f"{filename_norm} {ocr_norm}".strip()

    parsed_formula_names = {
        _normalize(item.get("formula", ""))
        for side in (parsed_equation or {}).values()
        if isinstance(side, list)
        for item in side
        if isinstance(item, dict)
    }

    best_score = 0
    best_reaction: dict[str, Any] | None = None

    for reaction in COMMON_REACTIONS:
        score = 0

        if parsed_equation:
            if not _formulas_match(parsed_equation, reaction):
                continue
            score += 1000

        # Exact reaction_name match in text
        rname_norm = _normalize(reaction["reaction_name"])
        if rname_norm and rname_norm == ocr_norm:
            score += 500
        elif rname_norm and rname_norm in ocr_norm:
            score += 200

        for alias in reaction.get("aliases", []):
            alias_norm = _normalize(alias)
            if alias_norm and alias_norm in filename_norm:
                score += 100

        for alias in reaction.get("aliases", []):
            alias_norm = _normalize(alias)
            if parsed_equation and any(
                alias_norm in formula or formula in alias_norm
                for formula in parsed_formula_names
            ):
                continue
            if alias_norm and alias_norm in ocr_norm:
                score += 80

        if not parsed_equation:
            for term in reaction["key"].split():
                if len(term) >= 2 and term in haystack:
                    score += 1
            for token in _normalize(reaction["equation"]).split():
                if len(token) >= 2 and token in haystack:
                    score += 1
            for name in (reaction.get("reactants") or []) + (reaction.get("products") or []):
                if _normalize(name) in haystack:
                    score += 2

        if score > best_score:
            best_score = score
            best_reaction = reaction

    # When an equation arrow is present but parsing failed (e.g. "CH4 + O2 -> ?"),
    # do not guess a reaction from a single reactant alias like "ch4" or "h2".
    if not parsed_equation and "->" in (extracted_text or ""):
        if best_score < 200:
            return None
    elif best_score < 80:
        return None
    return best_reaction


def _parse_smiles_reaction_input(raw: str) -> tuple[list[str], list[str]] | None:
    """Parse reaction SMILES (`A.B>>C.D` or `A + B -> C + D`) if all tokens are valid SMILES."""
    text = (raw or "").strip()
    if ">>" in text:
        parts = text.split(">>", 1)
        left_parts = [p.strip() for p in parts[0].split(".") if p.strip()]
        right_parts = [p.strip() for p in parts[1].split(".") if p.strip()]
    elif "->" in text or "→" in text:
        arrow = "->" if "->" in text else "→"
        parts = text.split(arrow, 1)
        left_parts = [p.strip() for p in parts[0].split("+") if p.strip()]
        right_parts = [p.strip() for p in parts[1].split("+") if p.strip()]
    else:
        return None

    if not left_parts or not right_parts:
        return None

    try:
        for s in left_parts + right_parts:
            validate_smiles_string(s)
        return left_parts, right_parts
    except ValueError:
        return None


def _build_curated_payload(
    reaction: dict[str, Any],
    *,
    prediction_source: str,
    extracted_text: str = "",
    ocr_confidence: float | None = None,
    requires_verification: bool = False,
    ocr_conditions: dict[str, Any] | None = None,
    ml_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build complete DB-compatible & API-compatible reaction result from a curated record."""
    viz = build_visualization_data(reaction)
    explanations = build_educational_explanations(reaction)

    # Merge any OCR-parsed conditions onto the visualization metadata without overwriting curated facts.
    conditions_obj = {
        "conditions": reaction.get("conditions") or [],
        "reagents": reaction.get("reagents") or [],
        "catalysts": reaction.get("catalysts") or ([reaction["catalyst"]] if reaction.get("catalyst") else []),
        "solvents": reaction.get("solvents") or [],
        "temperature": reaction.get("temperature"),
        "pressure": reaction.get("pressure"),
        "ocr_extracted": ocr_conditions or {},
    }

    viz["metadata"] = {
        "reaction_id": reaction["reaction_id"],
        "difficulty": reaction["difficulty"],
        "prediction_source": prediction_source,
        "reaction_category": reaction.get("reaction_category") or reaction.get("reaction_type"),
        "conditions_detail": conditions_obj,
        "explanations": explanations,
        "scientific_references": reaction.get("scientific_references") or [],
        "validation_status": reaction.get("validation_status", "VALIDATED_CURATED"),
        "ml_auxiliary": ml_info or {},
    }

    return {
        "reaction_id": reaction["reaction_id"],
        "reaction_name": reaction["reaction_name"],
        "difficulty": reaction["difficulty"],
        "prediction_source": prediction_source,
        "equation": reaction["equation"],
        "reaction_type": reaction["reaction_type"],
        "summary": reaction["summary"],
        "mechanism": reaction["mechanism"],
        "reactants": reaction["reactants"],
        "products": reaction["products"],
        "reagents": reaction.get("reagents") or [],
        "solvents": reaction.get("solvents") or [],
        "conditions": reaction.get("conditions") or [],
        "conditions_detail": conditions_obj,
        "catalyst": reaction.get("catalyst"),
        "temperature": reaction.get("temperature"),
        "pressure": reaction.get("pressure"),
        "safety_notes": reaction.get("safety_notes"),
        "extracted_text": extracted_text,
        "ocr_confidence": ocr_confidence,
        "requires_verification": requires_verification,
        "bond_changes": viz.get("bond_changes") or reaction.get("bond_changes") or {},
        "mechanism_steps": viz.get("mechanism_steps") or reaction.get("mechanism_steps") or [],
        "explanations": explanations,
        "scientific_references": reaction.get("scientific_references") or [],
        "validation_status": reaction.get("validation_status", "VALIDATED_CURATED"),
        "ml_auxiliary": ml_info or {},
        "visualization_data": viz,
    }


def _build_unsupported_payload(
    *,
    input_text: str = "",
    ocr_confidence: float | None = None,
    reason: str = "",
    ocr_conditions: dict[str, Any] | None = None,
    ml_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Return an explicit UNSUPPORTED_INPUT response without fabricating products."""
    summary = (
        "ChemVision could not verify this reaction against its curated chemistry library or "
        "validated ML model. No product has been fabricated. Please review or edit the extracted "
        "equation, or choose one of the Easy / Medium / Hard demonstration reactions."
    )
    if reason:
        summary = f"{reason} {summary}"

    viz = {
        "engine": "unavailable",
        "molecules": {"reactants": [], "products": []},
        "bond_changes": {"broken_bonds": [], "formed_bonds": [], "changed_bond_orders": [], "participating_atoms": []},
        "mechanism_steps": [],
        "metadata": {
            "reaction_id": None,
            "difficulty": None,
            "prediction_source": "UNSUPPORTED_INPUT",
            "conditions_detail": {"ocr_extracted": ocr_conditions or {}},
            "ml_auxiliary": ml_info or {},
            "validation_status": "UNSUPPORTED_OR_NEEDS_REVIEW",
        },
    }

    return {
        "reaction_id": None,
        "reaction_name": "Unverified / Unsupported Reaction",
        "difficulty": None,
        "prediction_source": "UNSUPPORTED_INPUT",
        "equation": input_text or None,
        "reaction_type": "Requires review",
        "summary": summary,
        "mechanism": "No mechanism generated until a validated reaction is matched or provided.",
        "reactants": [],
        "products": [],
        "reagents": (ocr_conditions or {}).get("reagents", []),
        "solvents": (ocr_conditions or {}).get("solvents", []),
        "conditions": [],
        "conditions_detail": {"ocr_extracted": ocr_conditions or {}},
        "catalyst": ", ".join((ocr_conditions or {}).get("catalysts", [])) or None,
        "temperature": (ocr_conditions or {}).get("temperature"),
        "pressure": (ocr_conditions or {}).get("pressure"),
        "safety_notes": "Review the source input and confirm chemical species before laboratory use.",
        "extracted_text": input_text,
        "ocr_confidence": ocr_confidence,
        "requires_verification": True,
        "bond_changes": viz["bond_changes"],
        "mechanism_steps": [],
        "explanations": {},
        "scientific_references": [],
        "validation_status": "UNSUPPORTED_OR_NEEDS_REVIEW",
        "ml_auxiliary": ml_info or {},
        "visualization_data": viz,
    }


def resolve_reaction_from_image(
    path: Path,
    original_filename: str | None = None,
    *,
    run_ml_auxiliary: bool = True,
) -> dict[str, Any]:
    """Execute the full hybrid pipeline on an uploaded image."""
    # STEP 3: EasyOCR extraction
    ocr = extract_reaction_from_image(
        path,
        equation_matcher=lambda norm_txt, parsed: bool(
            match_common_reaction(norm_txt, None, parsed)
            or _recover_curated_equation(parsed["equation"] if parsed else norm_txt)
            or (not parsed and _match_arrowless_formula_set(norm_txt))
            or _match_diagram_keywords(norm_txt)
        ),
    )
    raw_text = ocr.get("raw_text", "")
    normalized_text = ocr.get("normalized_text", "")
    ocr_confidence = float(ocr.get("confidence", 0.0))
    parsed = ocr.get("parsed_equation")
    ocr_conditions = ocr.get("parsed_conditions") or parse_reaction_conditions(raw_text)

    # STEP 4 & 5: Auxiliary ML classifier inference + Faster R-CNN region localization
    ml_info: dict[str, Any] = {
        "model_used": "chemvision_classifier",
        "executed": False,
        "top_reaction": None,
        "confidence": None,
        "validation_status": "NOT_RUN",
        "is_reliable": False,
        "diagram_regions": {"executed": False, "structure_count": 0, "text_count": 0, "detections": []},
    }
    if run_ml_auxiliary:
        ml_res = classify_image(path, top_k=3)
        diagram_res = detect_diagram_regions(path, score_threshold=0.5)
        ml_info = {
            "model_used": ml_res.get("model_used", "none"),
            "executed": bool(ml_res.get("success")),
            "top_reaction": ml_res.get("top_reaction"),
            "confidence": ml_res.get("confidence"),
            "predictions": ml_res.get("predictions", []),
            "validation_status": ml_res.get("validation_status"),
            "is_reliable": bool(ml_res.get("is_reliable")),
            "validation_reason": ml_res.get("validation_reason") or ml_res.get("error"),
            "diagram_regions": diagram_res,
        }

    # STEP 6 & 7: Curated knowledge base resolution
    matched = None
    if not parsed and normalized_text and "->" not in normalized_text:
        matched = _match_arrowless_formula_set(normalized_text)
    if matched is None:
        matched = match_common_reaction(
            extracted_text=normalized_text,
            original_filename=original_filename,
            parsed_equation=parsed,
        )
    if matched is None and parsed:
        recovered = _recover_curated_equation(parsed["equation"]) or _recover_curated_equation(normalized_text)
        if recovered is not None:
            parsed = parse_equation(recovered["equation"])
            matched = recovered
    if matched is None and normalized_text:
        matched = _match_diagram_keywords(normalized_text)

    if matched is None:
        reason = ""
        if raw_text and not parsed:
            reason = "EasyOCR extracted text but could not parse a balanced chemical equation."
        elif not raw_text:
            reason = "EasyOCR could not extract readable equation text from this image."
        return _build_unsupported_payload(
            input_text=normalized_text or raw_text,
            ocr_confidence=ocr_confidence,
            reason=reason,
            ocr_conditions=ocr_conditions,
            ml_info=ml_info,
        )

    via = "formula_match" if (parsed and _formulas_match(parsed, matched)) else "alias_or_ocr"
    requires_verification = not (via == "formula_match" and ocr_confidence >= 0.55)

    return _build_curated_payload(
        matched,
        prediction_source="OCR_ASSISTED_MATCH",
        extracted_text=normalized_text or raw_text,
        ocr_confidence=ocr_confidence,
        requires_verification=requires_verification,
        ocr_conditions=ocr_conditions,
        ml_info=ml_info,
    )


def resolve_reaction_from_input(
    *,
    reaction_id: str | None = None,
    equation_text: str | None = None,
    smiles_text: str | None = None,
) -> dict[str, Any]:
    """Execute the hybrid pipeline from a demo reaction_id, equation text, or SMILES string."""
    # Case 1: Explicit demo reaction selection
    if reaction_id:
        curated = CURATED_REACTIONS_BY_ID.get(reaction_id.strip())
        if curated is None:
            return _build_unsupported_payload(
                input_text=reaction_id,
                reason=f"Curated reaction ID '{reaction_id}' was not found.",
            )
        return _build_curated_payload(
            curated,
            prediction_source="CURATED_LIBRARY_MATCH",
            extracted_text=curated["equation"],
            ocr_confidence=None,
            requires_verification=False,
        )

    # Case 2: SMILES reaction input (`A.B>>C.D` or `A + B -> C + D`)
    raw_smiles = (smiles_text or "").strip()
    if raw_smiles:
        parsed_smiles = _parse_smiles_reaction_input(raw_smiles)
        if parsed_smiles is not None:
            r_smiles, p_smiles = parsed_smiles
            curated = _smiles_match_curated(r_smiles, p_smiles)
            if curated is not None:
                return _build_curated_payload(
                    curated,
                    prediction_source="CURATED_LIBRARY_MATCH",
                    extracted_text=raw_smiles,
                    requires_verification=False,
                )
            # Valid reaction SMILES not in curated library -> verify balance + build RDKit 3D
            bal = validate_reaction_balance(r_smiles, p_smiles)
            if not bal["valid"]:
                return _build_unsupported_payload(
                    input_text=raw_smiles,
                    reason=f"Reaction SMILES failed stoichiometry/charge validation: {bal['reason']}",
                )
            custom_rxn = {
                "reaction_id": None,
                "reaction_name": "Custom Validated SMILES Reaction",
                "difficulty": "medium",
                "equation": f"{' + '.join(r_smiles)} -> {' + '.join(p_smiles)}",
                "reaction_type": "Custom RDKit Reaction",
                "reaction_category": "Custom",
                "summary": "Custom balanced reaction analyzed via RDKit SMILES validation and ETKDGv3 3D conformer generation.",
                "mechanism": "Educational connectivity comparison only; no curated mechanism record exists for this custom input.",
                "reactants": r_smiles,
                "products": p_smiles,
                "reagents": [],
                "catalysts": [],
                "catalyst": None,
                "solvents": [],
                "conditions": ["RDKit atom & charge balanced"],
                "temperature": None,
                "pressure": None,
                "coefficients": {"reactants": [1] * len(r_smiles), "products": [1] * len(p_smiles)},
                "smiles": {"reactants": r_smiles, "products": p_smiles},
                "safety_notes": "Custom SMILES input; verify chemical identity and hazards independently.",
                "validation_status": "RDKIT_BALANCED_CUSTOM",
            }
            viz = build_visualization_data(custom_rxn)
            explanations = build_educational_explanations(custom_rxn)
            viz["metadata"] = {
                "reaction_id": None,
                "difficulty": "medium",
                "prediction_source": "CURATED_LIBRARY_MATCH",
                "explanations": explanations,
                "validation_status": "RDKIT_BALANCED_CUSTOM",
            }
            return {
                **custom_rxn,
                "prediction_source": "CURATED_LIBRARY_MATCH",
                "conditions_detail": {"conditions": custom_rxn["conditions"]},
                "extracted_text": raw_smiles,
                "ocr_confidence": None,
                "requires_verification": True,
                "bond_changes": viz["bond_changes"],
                "mechanism_steps": viz["mechanism_steps"],
                "explanations": explanations,
                "scientific_references": [],
                "ml_auxiliary": {},
                "visualization_data": viz,
            }

        # Check if user entered a single molecule SMILES (not a reaction)
        try:
            validate_smiles_string(raw_smiles)
            return _build_unsupported_payload(
                input_text=raw_smiles,
                reason="Single-molecule SMILES detected. Enter a full reaction (`reactants>>products`) or use Molecular Studio for single molecules.",
            )
        except ValueError as exc:
            return _build_unsupported_payload(
                input_text=raw_smiles,
                reason=f"Invalid SMILES input: {exc}",
            )

    # Case 3: Plain text equation or reaction name
    raw_text = (equation_text or "").strip()
    if not raw_text:
        return _build_unsupported_payload(reason="No reaction input was provided.")

    # Check if user passed a reaction SMILES inside the text box
    if ">>" in raw_text:
        return resolve_reaction_from_input(smiles_text=raw_text)

    normalized = normalize_ocr_text(raw_text)
    parsed = parse_equation(normalized)
    conditions = parse_reaction_conditions(raw_text)

    matched = match_common_reaction(normalized, None, parsed)
    if matched is None and parsed:
        matched = _recover_curated_equation(normalized)

    if matched is None:
        # Try SMILES reaction parsing if `->` was used with SMILES tokens
        if "->" in normalized:
            smiles_try = _parse_smiles_reaction_input(raw_text)
            if smiles_try is not None:
                return resolve_reaction_from_input(smiles_text=raw_text)
        return _build_unsupported_payload(
            input_text=normalized or raw_text,
            reason="Input did not match a validated reaction in the ChemVision knowledge base.",
            ocr_conditions=conditions,
        )

    return _build_curated_payload(
        matched,
        prediction_source="CURATED_LIBRARY_MATCH",
        extracted_text=normalized or raw_text,
        ocr_confidence=None,
        requires_verification=False,
        ocr_conditions=conditions,
    )
