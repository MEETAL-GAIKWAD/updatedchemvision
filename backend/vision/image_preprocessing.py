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

    variants: list[tuple[str, Any]] = []

    # 1. Original BGR
    variants.append(("original", bgr))

    # 2. Grayscale
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    variants.append(("grayscale", gray))

    # 3. Noise removal (fast bilateral / median)
    denoised = cv2.bilateralFilter(gray, d=5, sigmaColor=50, sigmaSpace=50)
    variants.append(("denoised", denoised))

    # 4. CLAHE contrast enhancement
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    variants.append(("clahe", enhanced))

    # 5. Otsu binary threshold
    _, otsu = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    variants.append(("otsu", otsu))

    # 6. Inverted Otsu (for light text on dark background)
    variants.append(("inverted_otsu", cv2.bitwise_not(otsu)))

    # 7. Upscaled 2x for small images
    h, w = gray.shape[:2]
    if max(h, w) < 800:
        upscaled = cv2.resize(bgr, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)
        variants.append(("upscaled_2x", upscaled))

    # 8. Morphological dilation for thin subscripts/glyphs
    kernel = np.ones((2, 2), np.uint8)
    dilated = cv2.dilate(otsu, kernel, iterations=1)
    variants.append(("dilated", dilated))

    return variants
