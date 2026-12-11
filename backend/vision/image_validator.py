"""Image upload and byte-level validation using Pillow."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status

ALLOWED_CONTENT_TYPES: dict[str, str] = {
    "image/png": ".png",
    "image/x-png": ".png",
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/pjpeg": ".jpg",
    "image/webp": ".webp",
}

ALLOWED_EXTENSIONS: dict[str, str] = {
    ".png": ".png",
    ".jpg": ".jpg",
    ".jpeg": ".jpg",
    ".webp": ".webp",
}


def validate_image_file(path: Path) -> dict[str, Any]:
    """Verify that `path` is a readable PNG, JPG, or WEBP image via Pillow."""
    try:
        from PIL import Image, UnidentifiedImageError
    except ImportError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Pillow is required for image validation.",
        ) from exc

    if not path.is_file():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Image file does not exist.")

    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            fmt = (image.format or "").upper()
            width, height = image.size
            mode = image.mode
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is not a valid PNG, JPG, or WEBP image.",
        ) from exc

    if fmt not in {"PNG", "JPEG", "WEBP"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported image format '{fmt}'. Upload PNG, JPG, or WEBP.",
        )
    if width < 8 or height < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Image dimensions are too small for OCR.",
        )

    return {"valid": True, "format": fmt, "width": width, "height": height, "mode": mode}


def validate_and_save_upload(file: UploadFile, upload_dir: Path, max_upload_mb: int = 8) -> tuple[Path, str, dict[str, Any]]:
    """Stream, size-check, save, and byte-verify an uploaded image."""
    content_type = (file.content_type or "").split(";")[0].strip().lower()
    suffix = Path(file.filename or "").suffix.lower()
    if content_type in ALLOWED_CONTENT_TYPES:
        extension = ALLOWED_CONTENT_TYPES[content_type]
    elif content_type in ("", "application/octet-stream") and suffix in ALLOWED_EXTENSIONS:
        extension = ALLOWED_EXTENSIONS[suffix]
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Upload a PNG, JPG, or WEBP image.",
        )

    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid4().hex}{extension}"
    destination = upload_dir / safe_name
    max_bytes = max_upload_mb * 1024 * 1024

    size = 0
    with destination.open("wb") as buffer:
        while chunk := file.file.read(1024 * 1024):
            size += len(chunk)
            if size > max_bytes:
                destination.unlink(missing_ok=True)
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"Image too large. Maximum is {max_upload_mb} MB.",
                )
            buffer.write(chunk)

    if size == 0:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded image file is empty.")

    file.file.seek(0)
    try:
        meta = validate_image_file(destination)
        meta["size_bytes"] = size
    except Exception:
        destination.unlink(missing_ok=True)
        raise

    return destination, safe_name, meta
