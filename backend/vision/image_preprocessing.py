"""OpenCV preprocessing variants for EasyOCR chemical text extraction."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def preprocess_image_variants(path: Path) -> list[tuple[str, Any]]:
    """Produce labeled OpenCV image arrays (grayscale, denoised, CLAHE, Otsu, etc.).

    Returns an empty list if OpenCV is unavailable or image decoding fails.
    """
    try:
        import cv2
        import numpy as np
    except ImportError:
        return []

    bgr = cv2.imread(str(path))
    if bgr is None:
        return []

    h, w = bgr.shape[:2]
    max_dim = max(h, w)
    if max_dim > 1400:
        scale = 1400.0 / max_dim
        bgr = cv2.resize(
            bgr,
            (max(1, int(w * scale)), max(1, int(h * scale))),
            interpolation=cv2.INTER_AREA,
        )
        h, w = bgr.shape[:2]

    variants: list[tuple[str, Any]] = []

    # 1. Original BGR (fastest & clearest for digital screenshots/equations)
    variants.append(("original", bgr))

    # 2. Upscaled 2x for small images where subscripts (2, 3, 5, 6) are tiny
    if max(h, w) < 700:
        upscaled = cv2.resize(bgr, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)
        variants.append(("upscaled_2x", upscaled))

    # 3. CLAHE contrast enhancement on lightly denoised grayscale
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    denoised = cv2.bilateralFilter(gray, d=5, sigmaColor=50, sigmaSpace=50)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    variants.append(("clahe", enhanced))

    # 4. Otsu binary threshold (plus inverted Otsu only for dark-background images)
    _, otsu = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if float(gray.mean()) < 140.0:
        variants.append(("inverted_otsu", cv2.bitwise_not(otsu)))
    variants.append(("otsu", otsu))

    return variants
