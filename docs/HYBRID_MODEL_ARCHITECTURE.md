# ChemVision AI — Hybrid Model Architecture

## 1. Why a Hybrid Architecture?

1. **EasyOCR** reads printed/digital reaction text, reagents, catalysts, solvents, temperatures, and pressures—but **OCR is not a chemical molecular diagram recognizer**.
2. **Faster R-CNN (`sa_rxndiagram_detector`)** localizes `structure` and `text` bounding boxes (micro-F1 `0.5959` on 400 test images), which assists diagram layout awareness without claiming SMILES transcription.
3. The bundled **EfficientNet-B0 classifier** (`backend/models/chemvision_classifier/best_model.pth`) scored **1/54 (1.85%) top-1 accuracy** and **0.0085 macro-F1** (`docs/complete_test_evaluation.json`), with only `34.04%` test label coverage. It runs strictly as an auxiliary experimental signal behind a reliability gate (`MIN_PRODUCTION_MACRO_F1 = 0.75`).
4. Combining **EasyOCR + Region Localization + Gated Auxiliary ML + Curated Knowledge Base (17 reactions) + RDKit Cheminformatics + Three.js 3D Visualization** delivers scientifically accurate results while honestly surfacing provenance and uncertainty.

## 2. 10-Step Reaction Processing Pipeline (`backend/app/services/hybrid_resolver.py`)

```
User Input (Image / Text Equation / Reaction SMILES / Curated Demo ID)
   │
   ▼
[STEP 1-2] Input & Image Byte Validation (`vision/image_validator.py`)
   │
   ▼
[STEP 3]   If Image: OpenCV 8-Variant Preprocessing + EasyOCR Extraction
   │       + Condition Parser (reagents, catalysts, solvents, T, P)
   ▼
[STEP 4-5] Auxiliary EfficientNet-B0 Classifier + Validation Gate
   │       + Faster R-CNN Diagram Region Localization (`structure` / `text` boxes)
   ▼
[STEP 6-7] Curated Knowledge Base Lookup (`COMMON_REACTIONS`, 17 reactions)
   │       or RDKit Atom/Charge-Balanced Custom SMILES Analysis
   │       (No match -> explicit `UNSUPPORTED_INPUT` + editable OCR UI)
   ▼
[STEP 8]   RDKit Molecular Processing (`chemistry/`):
   │       SMILES validation, properties, ETKDGv3 3D conformers, UFF/MMFF94,
   │       ionic fragment separation, bond transformation analysis
   ▼
[STEP 9]   Visualization & Educational Walkthrough Generation:
   │       Broken/formed/changed bonds, 4-stage mechanism steps,
   │       Beginner & Detailed 8-point explanations
   ▼
[STEP 10]  JSON Response + Optional History Persistence -> Three.js 3D Viewer
```

## 3. Result Provenance Labels (`prediction_source`)

Every response explicitly labels where the result came from:
- `MODEL_PREDICTION`: Reserved for ML classifier predictions that pass both held-out benchmark reliability (`macro_f1 >= 0.75`) and per-sample confidence (`>= 0.70`).
- `OCR_ASSISTED_MATCH`: Matched against the curated library from an uploaded image via EasyOCR + chemical formula/equation parsing.
- `CURATED_LIBRARY_MATCH`: Matched directly from a user-selected Easy/Medium/Hard demo reaction, text equation, or SMILES input (plus validated custom SMILES analysis).
- `USER_CORRECTED_INPUT`: Re-analyzed after the user reviewed and edited extracted OCR text in the visualizer.
- `UNSUPPORTED_INPUT`: Unrecognized, invalid, or unbalanced input; no product is fabricated, and the user is guided to edit or select a supported reaction.
