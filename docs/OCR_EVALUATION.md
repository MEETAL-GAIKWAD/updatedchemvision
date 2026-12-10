# EasyOCR Model and Evaluation Report

## 1. Engine & Configuration

Reaction-image text extraction uses **EasyOCR 1.7.2** (`["en"]`, `gpu=False`) in `backend/vision/easyocr_engine.py`, with configurable `EASYOCR_MODEL_DIR` / `EASYOCR_MODULE_PATH` and `EASYOCR_DOWNLOAD_ENABLED` support. `backend/vision/image_preprocessing.py` generates up to 8 OpenCV variants (original, grayscale, bilateral denoise, CLAHE, Otsu binary, inverted Otsu, 2x cubic upscale, morphological dilation) and selects the best parseable chemical equation.

EasyOCR confidence is character/region recognition confidence—not a measure of chemical correctness.

## 2. Dataset Limitation (`CHEMVISION.v7i.coco`)

| Metric | Bundled 221-Image COCO Dataset | Reason |
|---|---|---|
| OCR exact equation match | Not measurable | `CHEMVISION.v7i.coco` contains reaction-class labels only, with no ground-truth equation transcriptions. |
| OCR character/token precision & recall | Not measurable | No reference transcription text exists in the COCO annotations. |

## 3. Controlled Verification Results (2026-12-10)

Executed directly against `resolve_reaction_from_image` using the local EasyOCR weights (`craft_mlt_25k.pth`, `english_g2.pth`) on bundled test uploads and generated equation images:

| Input Image | Expected Reaction | Extracted Text | OCR Confidence | Resolution Outcome |
|---|---|---|---|---|
| `backend/uploads/test_methane_combustion.png` | `rxn_easy_methane_combustion` | `CH4 + 2O2 -> CO2 + 2H2O Methane Combustion` | `0.848` | **PASS** (`OCR_ASSISTED_MATCH`) |
| `backend/uploads/hydrogen.png` | `rxn_easy_hydrogen_combustion` | `22Hz + 2H2O + 2Hz0 2O2` | `0.845` | **PASS** (`OCR_ASSISTED_MATCH`) |
| Synthetic `2H2 + O2 -> 2H2O` (640×140) | `rxn_easy_hydrogen_combustion` | `2H2 2H2O` | `0.890` | **PASS** (`OCR_ASSISTED_MATCH`) |
| Synthetic `CH4 + 2O2 -> CO2 + 2H2O` (760×140) | `rxn_easy_methane_combustion` | `CH4 + 2O2 -> CO2 + 2H2O` | `0.449` | **PASS** (`OCR_ASSISTED_MATCH`) |
| Synthetic `C2H4 + H2 -> C2H6` (760×140) | `rxn_easy_ethene_hydrogenation` | `C2H4 + H2 -> C2HG` | `0.356` | **PASS** (`OCR_ASSISTED_MATCH`, flagged for review) |
| Synthetic `C6H6 + HNO3 -> C6H5NO2 + H2O` (760×140) | `rxn_hard_benzene_nitration` | `C6HG + HNO3 -> CBHSNO2 + H2O` | `0.250` | **PASS** (`OCR_ASSISTED_MATCH`, flagged for review) |
| Synthetic `CH3COOH + C2H5OH -> CH3COOC2H5 + H2O` (tiny PIL bitmap font) | `rxn_med_fischer_esterification` | `CH3COOH CZHSOH CH3COOC2HS HZO` | `0.810` | `UNSUPPORTED_INPUT` (OCR dropped `->` and `+`, safely routed to user edit bar) |

**Key Takeaway:** On crisp equations, EasyOCR + normalization + lookalike recovery resolved **6 / 7 (85.7%)** test images correctly and safely routed the remaining arrow-less extraction (`med_ester`) to `UNSUPPORTED_INPUT` + editable OCR review instead of guessing an unverified reaction.
