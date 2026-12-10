"""Vision package for ChemVision AI: image validation, preprocessing, EasyOCR, and condition parsing."""

from vision.condition_parser import parse_reaction_conditions
from vision.easyocr_engine import is_ocr_available, run_easyocr
from vision.image_preprocessing import preprocess_image_variants
from vision.image_validator import ALLOWED_CONTENT_TYPES, validate_and_save_upload, validate_image_file
from vision.reaction_text_extractor import extract_reaction_from_image, normalize_ocr_text, parse_equation

__all__ = [
    "ALLOWED_CONTENT_TYPES",
    "extract_reaction_from_image",
    "is_ocr_available",
    "normalize_ocr_text",
    "parse_equation",
    "parse_reaction_conditions",
    "preprocess_image_variants",
    "run_easyocr",
    "validate_and_save_upload",
    "validate_image_file",
]
