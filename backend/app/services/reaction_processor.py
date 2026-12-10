"""
Reaction processor for ChemVision AI.

Delegates image validation to `vision.image_validator`, text/condition
extraction to `vision.reaction_text_extractor`, and hybrid resolution + RDKit
visualization generation to `app.services.hybrid_resolver`.

All existing helper names (`save_upload`, `extract_text_from_image`,
`normalize_ocr_text`, `parse_equation`, `match_common_reaction`,
`_recover_curated_equation`, `_matched_result`, `process_reaction_image`) are
preserved for backwards compatibility with existing callers and tests.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import UploadFile

from app.core.config import get_settings
from app.services.hybrid_resolver import (
    _build_curated_payload,
    _formulas_match,
    _recover_curated_equation,
    match_common_reaction,
    resolve_reaction_from_image,
)
from vision.image_validator import ALLOWED_CONTENT_TYPES, validate_and_save_upload
from vision.reaction_text_extractor import extract_reaction_from_image, normalize_ocr_text, parse_equation


def save_upload(file: UploadFile) -> tuple[Path, str]:
    settings = get_settings()
    dest, safe_name, _meta = validate_and_save_upload(
        file, settings.upload_dir, settings.max_upload_mb
    )
    return dest, safe_name


def extract_text_from_image(path: Path) -> tuple[str, float]:
    res = extract_reaction_from_image(
        path,
        equation_matcher=lambda norm, parsed: bool(
            match_common_reaction(norm, None, parsed) or _recover_curated_equation(norm)
        ),
    )
    return res.get("raw_text", ""), float(res.get("confidence", 0.0))


def _matched_result(
    matched: dict[str, Any],
    extracted_text: str,
    ocr_confidence: float,
    identified_via: str = "matched",
) -> dict[str, Any]:
    requires_verification = not (
        identified_via == "formula_match" and ocr_confidence >= 0.55
    )
    return _build_curated_payload(
        matched,
        prediction_source="OCR_ASSISTED_MATCH",
        extracted_text=extracted_text,
        ocr_confidence=ocr_confidence,
        requires_verification=requires_verification,
    )


def _reaction_db_fields(data: dict[str, Any]) -> dict[str, Any]:
    """Filter a resolved payload down to columns stored on the SQLAlchemy Reaction model."""
    allowed = {
        "reaction_id",
        "reaction_name",
        "difficulty",
        "prediction_source",
        "equation",
        "reaction_type",
        "summary",
        "mechanism",
        "reactants",
        "products",
        "conditions",
        "catalyst",
        "temperature",
        "safety_notes",
        "extracted_text",
        "ocr_confidence",
        "requires_verification",
        "visualization_data",
    }
    return {k: v for k, v in data.items() if k in allowed}


def process_reaction_image(
    path: Path,
    original_filename: str | None,
) -> dict[str, Any]:
    """Full hybrid pipeline returning Reaction-model-compatible fields."""
    resolved = resolve_reaction_from_image(path, original_filename, run_ml_auxiliary=True)
    return _reaction_db_fields(resolved)
