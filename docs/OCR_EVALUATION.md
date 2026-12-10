# EasyOCR model and evaluation status

## Model used

Reaction-image text extraction uses **EasyOCR 1.7.2**, initialized for English with `easyocr.Reader(["en"], gpu=False)` in `backend/app/services/reaction_processor.py`. The upload path tries several OpenCV image variants and chooses a text result using its length and EasyOCR confidence. The displayed per-upload value is the average confidence returned by EasyOCR for its detected text regions.

That confidence is not model accuracy, precision, or recall. It should not be interpreted as the probability that the chemical equation is correct.

## Accuracy, precision, and recall

| Metric | Result for the bundled project data | Why |
|---|---:|---|
| OCR accuracy / exact equation match | Not measured | The bundled 221-image COCO dataset labels reaction regions/classes; it has no reference equation transcriptions. |
| OCR precision | Not measured | There are no ground-truth character/token labels to count correct and incorrect OCR detections. |
| OCR recall | Not measured | There are no ground-truth equation characters/tokens to count missed OCR content. |

Reporting a numeric OCR score from the current COCO category labels would be invalid: those labels describe reaction classes, not the text visible in each image. No OCR accuracy, precision, or recall is claimed for EasyOCR in this repository.

## Recommended evaluation when transcriptions are collected

Create a held-out set of reaction images with manually reviewed, exact equation transcriptions and source-document IDs. Keep documents grouped across train/validation/test. Normalize Unicode subscripts and arrow glyphs consistently, but preserve a copy of the original transcription. Report:

- Exact equation match rate.
- Character error rate (CER) and token error rate.
- Formula-token precision, recall, and F1 after a chemistry-aware parser maps subscripts and coefficients consistently.
- Parseable-equation rate and balanced-equation accuracy as separate chemistry checks.
- Mean confidence and error rate by confidence range, so confidence is not mistaken for correctness.
- Runtime by image size and preprocessing variant.

The EfficientNet-B0 reaction-category classifier is a separate model and separate task. Its complete saved test-manifest result is **1/54 top-1 accuracy (1.85%)**, macro-F1 **0.009**, and balanced accuracy **0.021**; it is disabled in live recognition. These classifier numbers are not EasyOCR metrics.
