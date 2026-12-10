# ChemVision AI — Model Evaluation Report

All metrics below are directly read from the saved evaluation artifacts in this repository. No metrics are fabricated or extrapolated.

## 1. EfficientNet-B0 Reaction Classifier (`backend/models/chemvision_classifier/`)

- **Architecture**: ImageNet-pretrained `efficientnet_b0` with 32-class linear classifier head (`ml/model.py`).
- **Dataset**: `CHEMVISION.v7i.coco` (153 train / 14 valid / 54 test images; 89 raw labels across splits).
- **Complete Held-Out Test Manifest Evaluation (`docs/complete_test_evaluation.json`)**:
  - Total test images evaluated: **54** (0 excluded)
  - Top-1 accuracy: **1 / 54 (1.85%)**
  - Top-3 accuracy: **4 / 54 (7.41%)**
  - Macro-F1: **0.0085**
  - Balanced accuracy: **0.0213**
  - Training class-map coverage of test labels: **34.04%** (31 canonical test classes absent from training)
- **Legacy Overlap Subset (`backend/models/chemvision_classifier/eval_report.json`)**:
  - Evaluated only the 21 test images overlapping training classes: **1 / 21 (4.76%)** top-1, **4 / 21 (19.05%)** top-3.
- **Role in Hybrid Pipeline**: Integrated via `ml_classifier.py` as an auxiliary signal with a strict validation gate (`MIN_PRODUCTION_MACRO_F1 = 0.75`, `CONFIDENCE_ACCEPT_THRESHOLD = 0.70`). Because the current checkpoint does not pass the reliability gate, live identification safely falls back to EasyOCR + Curated Knowledge Base.

## 2. SA-RxnDiagram Detector (`backend/models/sa_rxndiagram_detector/`)

- **Architecture**: Faster R-CNN MobileNetV3-Large FPN (`ml/sa_rxndiagram.py`) trained to localize `structure` and `text` bounding boxes.
- **Test Evaluation (`backend/models/sa_rxndiagram_detector/test_metrics.json`, 400 images)**:
  - Micro-Precision: **0.7566**
  - Micro-Recall: **0.4915**
  - Micro-F1: **0.5959**
  - `structure` class: Precision **0.7943**, Recall **0.6646**, F1 **0.7237** (TP=2835, FP=734, FN=1431)
  - `text` class: Precision **0.6786**, Recall **0.3018**, F1 **0.4178** (TP=1174, FP=556, FN=2716)
- **Limitation**: Object-detection bounding boxes localize regions only; they do not transcribe SMILES or predict reaction products.

## 3. EasyOCR Pipeline (`backend/vision/`)

- **Engine**: EasyOCR `1.7.2` (`["en"]`, `gpu=False`) with 8 OpenCV preprocessing variants (original, grayscale, bilateral denoise, CLAHE, Otsu, inverted Otsu, 2x cubic upscale, dilation).
- **Capabilities**: Extracts equation text, reagents, catalysts, solvents, temperatures, and pressures; flags low-confidence (`< 0.55`) or unparseable images for user review via an editable equation bar.
- **Evaluation Status**: Exact OCR CER/WER on `CHEMVISION.v7i.coco` is not numerically scored because the COCO dataset contains category labels without reference equation transcriptions.
