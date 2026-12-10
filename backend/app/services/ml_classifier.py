"""
ChemVision AI — ML Classifier & Model Status Service.

Wraps:
  1. EfficientNet-B0 reaction type classifier (`chemvision_classifier/best_model.pth`)
  2. Faster R-CNN MobileNetV3-Large diagram detector (`sa_rxndiagram_detector/best_model.pth`)

Honest evaluation policy:
  - The EfficientNet-B0 checkpoint scored 1/54 (1.85%) top-1 and 0.0085 macro-F1 on
    the complete test manifest (`docs/complete_test_evaluation.json`). Its predictions
    are surfaced with full metadata when run, then validated against strict
    reliability criteria before falling back to the curated reaction knowledge base.
  - The SA-RxnDiagram detector detects `structure` and `text` regions (micro-F1 0.596
    on 400 test images); it does not transcribe SMILES or predict reaction products.
"""
from __future__ import annotations

import json
import logging
import threading
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_BASE = Path(__file__).resolve().parents[3]
_ML_DIR = _BASE / "ml"
_CKPT = _BASE / "backend" / "models" / "chemvision_classifier" / "best_model.pth"
_CMAP = _BASE / "backend" / "models" / "chemvision_classifier" / "class_map.json"
_TEST_EVAL = _BASE / "docs" / "complete_test_evaluation.json"
_LEGACY_EVAL = _BASE / "backend" / "models" / "chemvision_classifier" / "eval_report.json"

_DETECTOR_CKPT = _BASE / "backend" / "models" / "sa_rxndiagram_detector" / "best_model.pth"
_DETECTOR_METRICS = _BASE / "backend" / "models" / "sa_rxndiagram_detector" / "test_metrics.json"

_state: dict[str, Any] | None = None
_detector_state: dict[str, Any] | None = None
_lock = threading.Lock()
_detector_lock = threading.Lock()

# Minimum confidence & reliability gate required for an autonomous MODEL_PREDICTION.
CONFIDENCE_ACCEPT_THRESHOLD = 0.70
CLASSIFIER_HELD_OUT_MACRO_F1 = 0.0085
MIN_PRODUCTION_MACRO_F1 = 0.75


def _read_json_safe(path: Path) -> dict[str, Any] | None:
    try:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return None


def _load() -> dict[str, Any]:
    """Load EfficientNet-B0 checkpoint once; return state dict."""
    global _state
    if _state is not None:
        return _state
    with _lock:
        if _state is not None:
            return _state

        import sys
        if str(_ML_DIR) not in sys.path:
            sys.path.insert(0, str(_ML_DIR))

        try:
            import torch  # noqa: F401
            from torchvision import transforms
            from model import load_model_for_inference  # type: ignore

            model, idx_to_class, class_to_idx = load_model_for_inference(_CKPT, _CMAP, "cpu")
            tf = transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225],
                ),
            ])
            _state = {
                "ok": True,
                "model": model,
                "transform": tf,
                "idx_to_class": idx_to_class,
                "class_to_idx": class_to_idx,
            }
            logger.info("ChemVision ML classifier loaded (%d classes)", len(class_to_idx))
        except FileNotFoundError as exc:
            logger.warning("ML model not available: %s", exc)
            _state = {"ok": False, "reason": "Model checkpoint missing."}
        except Exception as exc:
            logger.warning("ML model load failed: %s", exc)
            _state = {"ok": False, "reason": str(exc)}

        return _state


def model_available() -> bool:
    return _load().get("ok", False)


def classify_image(image_path: str | Path, top_k: int = 3) -> dict[str, Any]:
    """Run EfficientNet-B0 inference and validate prediction reliability."""
    st = _load()
    if not st.get("ok"):
        return {
            "success": False,
            "model_used": "none",
            "top_reaction": None,
            "confidence": None,
            "predictions": [],
            "validation_status": "MODEL_UNAVAILABLE",
            "is_reliable": False,
            "error": st.get("reason", "unavailable"),
        }

    try:
        import torch
        from PIL import Image

        img = Image.open(image_path).convert("RGB")
        tensor = st["transform"](img).unsqueeze(0)

        with torch.no_grad():
            logits = st["model"](tensor)
            probs = torch.softmax(logits, dim=1)[0]

        k = min(top_k, probs.shape[0])
        top_p, top_i = torch.topk(probs, k)
        preds = [
            {
                "reaction_type": st["idx_to_class"][i.item()],
                "confidence": round(p.item(), 4),
            }
            for p, i in zip(top_p, top_i)
        ]

        top_pred = preds[0]["reaction_type"] if preds else None
        top_conf = preds[0]["confidence"] if preds else 0.0
        validation = validate_model_prediction(top_pred, top_conf)

        return {
            "success": True,
            "model_used": "chemvision_classifier",
            "top_reaction": top_pred,
            "confidence": top_conf,
            "predictions": preds,
            "validation_status": validation["validation_status"],
            "is_reliable": validation["accepted"],
            "validation_reason": validation["reason"],
            "error": None,
        }
    except Exception as exc:
        logger.error("ML inference error: %s", exc)
        return {
            "success": False,
            "model_used": "none",
            "top_reaction": None,
            "confidence": None,
            "predictions": [],
            "validation_status": "INFERENCE_ERROR",
            "is_reliable": False,
            "error": str(exc),
        }


def validate_model_prediction(predicted_class: str | None, confidence: float | None) -> dict[str, Any]:
    """Validate whether a classifier output can be trusted as an authoritative reaction identity."""
    eval_data = _read_json_safe(_TEST_EVAL) or {}
    macro_f1 = float(eval_data.get("macro_f1", CLASSIFIER_HELD_OUT_MACRO_F1))

    if not predicted_class or confidence is None:
        return {
            "accepted": False,
            "validation_status": "EMPTY_PREDICTION",
            "reason": "Classifier returned no prediction.",
        }

    if macro_f1 < MIN_PRODUCTION_MACRO_F1:
        return {
            "accepted": False,
            "validation_status": "EXPERIMENTAL_MODEL_BELOW_GATE",
            "reason": (
                f"Saved EfficientNet-B0 complete-test macro-F1 ({macro_f1:.4f}) and top-1 accuracy "
                f"({eval_data.get('accuracy', 0.0185):.2%}) are below reliability threshold; "
                "falling back to EasyOCR + curated knowledge base."
            ),
        }

    if confidence < CONFIDENCE_ACCEPT_THRESHOLD:
        return {
            "accepted": False,
            "validation_status": "LOW_CONFIDENCE",
            "reason": f"Confidence {confidence:.2%} is below threshold {CONFIDENCE_ACCEPT_THRESHOLD:.0%}.",
        }

    return {
        "accepted": True,
        "validation_status": "VALIDATED",
        "reason": "Model output passed confidence and held-out benchmark gates.",
    }


def get_models_status() -> dict[str, Any]:
    """Return factual, unfabricated status and saved evaluation metrics for all models."""
    from vision.easyocr_engine import is_ocr_available

    test_eval = _read_json_safe(_TEST_EVAL)
    legacy_eval = _read_json_safe(_LEGACY_EVAL)
    detector_metrics = _read_json_safe(_DETECTOR_METRICS)
    class_map = _read_json_safe(_CMAP)
    per_class = test_eval.get("per_class", {}) if test_eval else {}
    class_count = len(per_class) if isinstance(per_class, dict) else 0
    macro_precision = (
        sum(float(item.get("precision", 0.0)) for item in per_class.values()) / class_count
        if class_count else None
    )
    macro_recall = (
        sum(float(item.get("recall", 0.0)) for item in per_class.values()) / class_count
        if class_count else None
    )

    return {
        "hybrid_mode": "EasyOCR + ML Auxiliary Signal + Curated Knowledge Base + RDKit ETKDGv3",
        "easyocr": is_ocr_available(),
        "reaction_classifier": {
            "name": "EfficientNet-B0 Reaction Classifier",
            "checkpoint_present": _CKPT.is_file(),
            "checkpoint_path": "backend/models/chemvision_classifier/best_model.pth",
            "num_classes": len(class_map) if isinstance(class_map, dict) else 0,
            "status": "experimental_auxiliary_only",
            "authoritative_in_live_pipeline": False,
            "complete_test_evaluation": {
                "total_images": test_eval.get("total") if test_eval else None,
                "correct": test_eval.get("correct") if test_eval else None,
                "top1_accuracy": test_eval.get("accuracy") if test_eval else None,
                "top3_accuracy": test_eval.get("top3_accuracy") if test_eval else None,
                "macro_precision": macro_precision,
                "macro_recall": macro_recall,
                "macro_f1": test_eval.get("macro_f1") if test_eval else None,
                "balanced_accuracy": test_eval.get("balanced_accuracy") if test_eval else None,
                "class_map_coverage": test_eval.get("class_map_coverage") if test_eval else None,
            },
            "legacy_overlap_evaluation": {
                "total": legacy_eval.get("total") if legacy_eval else None,
                "accuracy": legacy_eval.get("accuracy") if legacy_eval else None,
            },
        },
        "diagram_detector": {
            "name": "Faster R-CNN MobileNetV3-Large FPN (SA-RxnDiagram)",
            "checkpoint_present": _DETECTOR_CKPT.is_file(),
            "checkpoint_path": "backend/models/sa_rxndiagram_detector/best_model.pth",
            "categories": ["structure", "text"],
            "status": "evaluated_standalone",
            "test_metrics": {
                "images_evaluated": detector_metrics.get("images_evaluated") if detector_metrics else None,
                "micro_precision": detector_metrics.get("micro_precision") if detector_metrics else None,
                "micro_recall": detector_metrics.get("micro_recall") if detector_metrics else None,
                "micro_f1": detector_metrics.get("micro_f1") if detector_metrics else None,
            },
        },
        "rdkit": _rdkit_status(),
    }


def _rdkit_status() -> dict[str, Any]:
    try:
        import rdkit  # type: ignore

        return {"installed": True, "version": getattr(rdkit, "__version__", "unknown")}
    except Exception as exc:
        return {"installed": False, "version": None, "error": str(exc)}


def reset_cache() -> None:
    """Force reload on next call."""
    global _state, _detector_state
    _state = None
    _detector_state = None


def _load_detector() -> dict[str, Any]:
    """Load Faster R-CNN SA-RxnDiagram region detector once."""
    global _detector_state
    if _detector_state is not None:
        return _detector_state
    with _detector_lock:
        if _detector_state is not None:
            return _detector_state

        import sys
        if str(_ML_DIR) not in sys.path:
            sys.path.insert(0, str(_ML_DIR))

        try:
            from sa_rxndiagram import load_detector  # type: ignore

            det_model = load_detector(_DETECTOR_CKPT, device="cpu")
            _detector_state = {"ok": True, "model": det_model}
            logger.info("SA-RxnDiagram detector loaded from %s", _DETECTOR_CKPT)
        except FileNotFoundError:
            _detector_state = {"ok": False, "reason": "Diagram detector checkpoint missing."}
        except Exception as exc:
            logger.warning("Diagram detector load failed: %s", exc)
            _detector_state = {"ok": False, "reason": str(exc)}
        return _detector_state


def detect_diagram_regions(image_path: str | Path, score_threshold: float = 0.5) -> dict[str, Any]:
    """Run Faster R-CNN diagram region localization (`structure` and `text` boxes only).

    Does NOT transcribe SMILES or molecular graphs; strictly localizes regions.
    """
    st = _load_detector()
    if not st.get("ok"):
        return {
            "executed": False,
            "model_used": "none",
            "detections": [],
            "structure_count": 0,
            "text_count": 0,
            "does_not_transcribe_smiles": True,
            "error": st.get("reason", "unavailable"),
        }
    try:
        import sys
        if str(_ML_DIR) not in sys.path:
            sys.path.insert(0, str(_ML_DIR))
        from sa_rxndiagram import predict_diagram  # type: ignore

        detections = predict_diagram(image_path, model=st["model"], device="cpu", score_threshold=score_threshold)
        structure_count = sum(1 for d in detections if d.get("category") == "structure")
        text_count = sum(1 for d in detections if d.get("category") == "text")
        return {
            "executed": True,
            "model_used": "sa_rxndiagram_detector",
            "detections": detections[:25],
            "structure_count": structure_count,
            "text_count": text_count,
            "does_not_transcribe_smiles": True,
            "note": "Faster R-CNN localizes structure and text regions only; it does not extract SMILES.",
            "error": None,
        }
    except Exception as exc:
        logger.warning("Diagram detector inference failed: %s", exc)
        return {
            "executed": False,
            "model_used": "none",
            "detections": [],
            "structure_count": 0,
            "text_count": 0,
            "does_not_transcribe_smiles": True,
            "error": str(exc),
        }
