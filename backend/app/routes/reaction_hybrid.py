"""Hybrid reaction analysis, curated examples, vision OCR, and model status endpoints."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import Response
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import get_current_user
from app.database import engine, get_db
from app.models import Reaction, User
from app.schemas import (
    HybridReactionResponse,
    ReactionAnalyzeRequest,
    ReactionExamplesFilter,
    ReactionValidateRequest,
    ReactionVisualizeRequest,
)
from app.services.common_reactions import COMMON_REACTIONS, CURATED_REACTIONS_BY_ID
from app.services.explanation_service import build_educational_explanations
from app.services.hybrid_resolver import (
    _build_curated_payload,
    _recover_curated_equation,
    match_common_reaction,
    resolve_reaction_from_image,
    resolve_reaction_from_input,
)
from app.services.ml_classifier import get_models_status
from app.services.reaction_processor import _reaction_db_fields
from chemistry.reaction_validator import validate_reaction_balance
from vision.image_validator import validate_and_save_upload
from vision.reaction_text_extractor import extract_reaction_from_image


router = APIRouter(tags=["hybrid reaction & vision"])


def _to_hybrid_response(resolved: dict[str, Any], saved_id: int | None = None) -> HybridReactionResponse:
    viz = resolved.get("visualization_data") or {}
    viz_available = viz.get("engine") == "rdkit"
    success = resolved.get("prediction_source") != "UNSUPPORTED_INPUT"
    return HybridReactionResponse(
        success=success,
        id=saved_id,
        reaction_id=resolved.get("reaction_id"),
        reaction_name=resolved.get("reaction_name", "Unknown Reaction"),
        difficulty=resolved.get("difficulty"),
        prediction_source=resolved.get("prediction_source", "UNSUPPORTED_INPUT"),
        equation=resolved.get("equation"),
        reactants=resolved.get("reactants") or [],
        products=resolved.get("products") or [],
        reagents=resolved.get("reagents") or [],
        catalyst=resolved.get("catalyst"),
        temperature=resolved.get("temperature"),
        pressure=resolved.get("pressure"),
        conditions=resolved.get("conditions_detail") or {"tags": resolved.get("conditions") or []},
        reaction_type=resolved.get("reaction_type"),
        summary=resolved.get("summary"),
        mechanism=resolved.get("mechanism"),
        safety_notes=resolved.get("safety_notes"),
        molecular_data=viz.get("molecules") or {},
        bond_changes=resolved.get("bond_changes") or {},
        mechanism_steps=resolved.get("mechanism_steps") or [],
        explanations=resolved.get("explanations") or {},
        scientific_references=resolved.get("scientific_references") or [],
        validation_status=resolved.get("validation_status", "VALIDATED_CURATED"),
        extracted_text=resolved.get("extracted_text"),
        ocr_confidence=resolved.get("ocr_confidence"),
        requires_verification=bool(resolved.get("requires_verification", False)),
        ml_auxiliary=resolved.get("ml_auxiliary") or {},
        visualization_data=viz,
        visualization_available=viz_available,
        explanation=resolved.get("summary") or "",
    )


def _curated_summary_item(rxn: dict[str, Any]) -> dict[str, Any]:
    return {
        "reaction_id": rxn["reaction_id"],
        "reaction_name": rxn["reaction_name"],
        "difficulty": rxn["difficulty"],
        "equation": rxn["equation"],
        "reaction_type": rxn["reaction_type"],
        "reaction_category": rxn.get("reaction_category", rxn["reaction_type"]),
        "reactants": rxn["reactants"],
        "products": rxn["products"],
        "reagents": rxn.get("reagents", []),
        "catalysts": rxn.get("catalysts", []),
        "catalyst": rxn.get("catalyst"),
        "solvents": rxn.get("solvents", []),
        "conditions": rxn.get("conditions", []),
        "temperature": rxn.get("temperature"),
        "pressure": rxn.get("pressure"),
        "smiles": rxn.get("smiles"),
        "summary": rxn["summary"],
        "validation_status": rxn.get("validation_status", "VALIDATED_CURATED"),
    }


@router.get("/api/reaction/examples")
def list_reaction_examples(difficulty: str | None = Query(default=None, pattern="^(easy|medium|hard)$")):
    items = [
        _curated_summary_item(r)
        for r in COMMON_REACTIONS
        if difficulty is None or r.get("difficulty") == difficulty
    ]
    counts = {
        tier: sum(1 for r in COMMON_REACTIONS if r.get("difficulty") == tier)
        for tier in ("easy", "medium", "hard")
    }
    return {"total": len(items), "counts": counts, "examples": items}


@router.post("/api/reaction/examples")
def filter_reaction_examples(payload: ReactionExamplesFilter):
    return list_reaction_examples(difficulty=payload.difficulty)


@router.get("/api/reaction/examples/{reaction_id}", response_model=HybridReactionResponse)
def get_reaction_example_detail(reaction_id: str):
    curated = CURATED_REACTIONS_BY_ID.get(reaction_id)
    if curated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reaction example not found.")
    resolved = _build_curated_payload(
        curated,
        prediction_source="CURATED_LIBRARY_MATCH",
        extracted_text=curated["equation"],
        requires_verification=False,
    )
    return _to_hybrid_response(resolved)


@router.post("/api/reaction/analyze", response_model=HybridReactionResponse)
def analyze_reaction(
    payload: ReactionAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resolved = resolve_reaction_from_input(
        reaction_id=payload.reaction_id,
        equation_text=payload.equation,
        smiles_text=payload.smiles,
    )
    saved_id: int | None = None
    if payload.save_history and resolved.get("prediction_source") != "UNSUPPORTED_INPUT":
        fields = _reaction_db_fields(resolved)
        record = Reaction(
            user_id=current_user.id,
            original_filename=payload.reaction_id or "text_input",
            image_path=None,
            **fields,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        saved_id = record.id

    return _to_hybrid_response(resolved, saved_id=saved_id)


@router.post("/api/reaction/predict", response_model=HybridReactionResponse)
def predict_reaction(
    payload: ReactionAnalyzeRequest,
    current_user: User = Depends(get_current_user),
):
    resolved = resolve_reaction_from_input(
        reaction_id=payload.reaction_id,
        equation_text=payload.equation,
        smiles_text=payload.smiles,
    )
    return _to_hybrid_response(resolved)


@router.post("/api/reaction/validate")
def validate_reaction_endpoint(payload: ReactionValidateRequest):
    if payload.reactant_smiles and payload.product_smiles:
        return validate_reaction_balance(
            payload.reactant_smiles,
            payload.product_smiles,
            payload.reactant_coefficients,
            payload.product_coefficients,
        )
    if payload.equation:
        resolved = resolve_reaction_from_input(equation_text=payload.equation)
        curated = CURATED_REACTIONS_BY_ID.get(resolved.get("reaction_id") or "")
        bal_details = None
        if curated and curated.get("smiles"):
            sm = curated["smiles"]
            coeffs = curated.get("coefficients") or {}
            bal_details = validate_reaction_balance(
                sm.get("reactants", []),
                sm.get("products", []),
                coeffs.get("reactants"),
                coeffs.get("products"),
                has_curated_mechanism=True,
            )
        return {
            "valid": resolved.get("prediction_source") != "UNSUPPORTED_INPUT",
            "reaction_id": resolved.get("reaction_id"),
            "reaction_name": resolved.get("reaction_name"),
            "prediction_source": resolved.get("prediction_source"),
            "equation": resolved.get("equation"),
            "reason": resolved.get("summary"),
            "validation_levels": bal_details["validation_levels"] if bal_details else None,
        }
    raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail="Provide either reactant_smiles + product_smiles or equation.",
    )


@router.post("/api/reaction/visualize", response_model=HybridReactionResponse)
def visualize_reaction_endpoint(payload: ReactionVisualizeRequest):
    resolved = resolve_reaction_from_input(
        reaction_id=payload.reaction_id,
        equation_text=payload.equation,
        smiles_text=payload.smiles,
    )
    return _to_hybrid_response(resolved)


@router.post("/api/vision/upload")
def vision_upload_and_ocr(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    settings = get_settings()
    saved_path, saved_name, meta = validate_and_save_upload(
        file, settings.upload_dir, settings.max_upload_mb
    )
    try:
        ocr = extract_reaction_from_image(
            saved_path,
            equation_matcher=lambda norm, parsed: bool(
                match_common_reaction(norm, None, parsed)
                or _recover_curated_equation(parsed["equation"] if parsed else norm)
            ),
        )
        return {
            "success": True,
            "filename": file.filename,
            "stored_name": saved_name,
            "image_meta": meta,
            "ocr": ocr,
            "editable_equation": ocr.get("normalized_text") or ocr.get("raw_text") or "",
        }
    finally:
        saved_path.unlink(missing_ok=True)


@router.post("/api/vision/recognize", response_model=HybridReactionResponse)
def vision_recognize_reaction(
    file: UploadFile = File(...),
    save_history: bool = Query(default=True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    saved_path, saved_name, _meta = validate_and_save_upload(
        file, settings.upload_dir, settings.max_upload_mb
    )
    try:
        resolved = resolve_reaction_from_image(saved_path, file.filename, run_ml_auxiliary=True)
        saved_id: int | None = None
        if save_history:
            fields = _reaction_db_fields(resolved)
            record = Reaction(
                user_id=current_user.id,
                original_filename=file.filename,
                image_path=f"/uploads/{saved_name}",
                **fields,
            )
            db.add(record)
            db.commit()
            db.refresh(record)
            saved_id = record.id
        else:
            saved_path.unlink(missing_ok=True)
        return _to_hybrid_response(resolved, saved_id=saved_id)
    except Exception:
        db.rollback()
        saved_path.unlink(missing_ok=True)
        raise


@router.get("/api/vision/samples")
def list_vision_samples():
    """Return preset reaction sample images for one-click OCR & CV demonstration."""
    return {
        "samples": [
            {
                "id": "methane_combustion",
                "label": "Methane Combustion (Easy)",
                "filename": "methane_combustion_sample.png",
                "equation": "CH4 + 2O2 -> CO2 + 2H2O",
            },
            {
                "id": "ethene_hydrogenation",
                "label": "Ethene Hydrogenation (Easy)",
                "filename": "ethene_hydrogenation_sample.png",
                "equation": "C2H4 + H2 -> C2H6",
            },
            {
                "id": "benzene_nitration",
                "label": "Benzene Nitration (Hard)",
                "filename": "benzene_nitration_sample.png",
                "equation": "C6H6 + HNO3 -> C6H5NO2 + H2O",
            },
        ]
    }


def _render_crisp_equation_png(equation: str, subtitle: str) -> bytes:
    """Render a crisp high-contrast PNG equation image for live OCR demo."""
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", (920, 220), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    font_main = None
    font_sub = None
    for candidate in (
        "arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "DejaVuSans-Bold.ttf",
        "DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ):
        try:
            font_main = ImageFont.truetype(candidate, 46)
            font_sub = ImageFont.truetype(candidate, 24)
            break
        except Exception:
            continue
    if font_main is None:
        font_main = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    draw.rectangle([(14, 14), (906, 206)], outline=(210, 228, 224), width=3)
    draw.text((48, 62), equation, fill=(10, 25, 32), font=font_main)
    draw.text((48, 140), subtitle, fill=(65, 95, 104), font=font_sub)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@router.get("/api/vision/samples/{sample_id}")
def get_vision_sample_image(sample_id: str):
    """Serve an allowlisted sample PNG image for one-click upload testing."""
    specs = {
        "methane_combustion": (
            Path(__file__).resolve().parents[2] / "uploads" / "test_methane_combustion.png",
            "CH4 + 2O2 -> CO2 + 2H2O",
            "Methane Combustion (Ignition, Exothermic)",
        ),
        "ethene_hydrogenation": (
            None,
            "C2H4 + H2 -> C2H6",
            "Ethene Hydrogenation (Ni / Pd Catalyst)",
        ),
        "benzene_nitration": (
            None,
            "C6H6 + HNO3 -> C6H5NO2 + H2O",
            "Benzene Nitration (conc. H2SO4, 55 C)",
        ),
    }
    spec = specs.get(sample_id)
    if spec is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sample image not found.")
    bundled_path, eq_text, sub_text = spec
    if bundled_path is not None and bundled_path.is_file():
        return Response(content=bundled_path.read_bytes(), media_type="image/png")
    return Response(content=_render_crisp_equation_png(eq_text, sub_text), media_type="image/png")


@router.get("/api/models/status")
def models_status():
    return get_models_status()


@router.get("/api/health")
def api_health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok", "database": "available", "curated_reactions": len(COMMON_REACTIONS)}
