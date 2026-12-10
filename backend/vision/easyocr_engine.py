"""Thread-safe EasyOCR reader singleton and text extraction wrapper."""

from __future__ import annotations

import logging
import os
import threading
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_ocr_reader = None
_ocr_lock = threading.Lock()
_ocr_error: str | None = None


def _resolve_model_storage_dir() -> str | None:
    """Resolve optional EasyOCR model directory from env or local workspace cache."""
    env_dir = (os.getenv("EASYOCR_MODEL_DIR") or os.getenv("EASYOCR_MODULE_PATH") or "").strip()
    if env_dir:
        return env_dir
    local_cache = Path(__file__).resolve().parents[1] / ".cache" / "easyocr"
    if local_cache.is_dir() and any(local_cache.glob("*.pth")):
        return str(local_cache)
    return None


def get_ocr_reader():
    """Return cached EasyOCR Reader(['en'], gpu=False) or None if unavailable."""
    global _ocr_reader, _ocr_error
    if _ocr_reader is not None:
        return _ocr_reader
    with _ocr_lock:
        if _ocr_reader is not None:
            return _ocr_reader
        try:
            import easyocr  # type: ignore

            logger.info("Initializing EasyOCR reader (first use)...")
            model_dir = _resolve_model_storage_dir()
            download_enabled = os.getenv("EASYOCR_DOWNLOAD_ENABLED", "true").strip().lower() != "false"
            kwargs: dict[str, Any] = {
                "gpu": False,
                "verbose": False,
                "download_enabled": download_enabled,
            }
            if model_dir:
                kwargs["model_storage_directory"] = model_dir
            _ocr_reader = easyocr.Reader(["en"], **kwargs)
            _ocr_error = None
            logger.info("EasyOCR reader initialized.")
        except Exception as exc:
            _ocr_error = str(exc)
            logger.warning("EasyOCR unavailable: %s", exc)
            _ocr_reader = None
        return _ocr_reader


def is_ocr_available() -> dict[str, Any]:
    """Check whether EasyOCR can be imported without forcing full weight download on status checks."""
    try:
        import easyocr  # type: ignore

        return {
            "installed": True,
            "version": getattr(easyocr, "__version__", "unknown"),
            "initialized": _ocr_reader is not None,
            "error": _ocr_error,
        }
    except Exception as exc:
        return {
            "installed": False,
            "version": None,
            "initialized": False,
            "error": str(exc),
        }


def run_easyocr(image_input: Any) -> dict[str, Any]:
    """Execute EasyOCR on an image path or numpy array, returning structured segments."""
    reader = get_ocr_reader()
    if reader is None:
        return {
            "available": False,
            "text": "",
            "confidence": 0.0,
            "segments": [],
            "error": _ocr_error or "EasyOCR reader is unavailable.",
        }

    try:
        raw_results = reader.readtext(image_input)
    except Exception as exc:
        return {
            "available": True,
            "text": "",
            "confidence": 0.0,
            "segments": [],
            "error": str(exc),
        }

    segments: list[dict[str, Any]] = []
    texts: list[str] = []
    confs: list[float] = []

    for item in raw_results or []:
        if len(item) < 2:
            continue
        bbox = item[0]
        text = str(item[1]).strip()
        conf = float(item[2]) if len(item) >= 3 else 0.0
        if not text:
            continue
        texts.append(text)
        confs.append(conf)
        segments.append({
            "text": text,
            "confidence": round(conf, 4),
            "bbox": [[round(float(pt[0]), 1), round(float(pt[1]), 1)] for pt in bbox] if bbox else [],
        })

    avg_conf = round(sum(confs) / len(confs), 3) if confs else 0.0
    return {
        "available": True,
        "text": " ".join(texts),
        "confidence": avg_conf,
        "segments": segments,
        "error": None,
    }
