# Existing classifier evaluation figures

## Scope

These figures describe the saved **EfficientNet-B0 reaction-class classifier** on the existing test manifest. They do not evaluate EasyOCR. The current test manifest contains 54 images and 47 canonical true classes; 31 true classes (33 images) are absent from the training class map. Because of this split defect and very small class support, these figures are diagnostic only and must not be presented as evidence of reliable generalization.

The classifier was evaluated against all 54 manifest images. Unseen labels count as incorrect; no samples were excluded. The original labels/predictions and full confusion matrix are recorded in `../docs/complete_test_evaluation.json`.

## Metrics

| Metric | Saved test result |
|---|---:|
| Top-1 accuracy | 1/54 = 1.85% |
| Top-3 accuracy | 4/54 = 7.41% |
| Macro F1 | 0.0085 |
| Balanced accuracy (macro recall) | 0.0213 = 2.13% |

The classifier is excluded from live reaction recognition. Its confusion matrix is sparse: only eight class labels were emitted as top-1 predictions across this test set.

## Figures

1. [Row-normalized confusion matrix (PDF)](figures/efficientnet_confusion_matrix.pdf) · [PNG](figures/efficientnet_confusion_matrix.png)
2. [Test metric summary (PDF)](figures/efficientnet_test_metrics.pdf) · [PNG](figures/efficientnet_test_metrics.png) · [SVG](figures/efficientnet_test_metrics.svg)
3. [Per-class recall (PDF)](figures/efficientnet_per_class_recall.pdf) · [PNG](figures/efficientnet_per_class_recall.png) · [SVG](figures/efficientnet_per_class_recall.svg)

The confusion matrix labels each nonzero cell with count and row percentage. Rows include support (`n`). The matrix is row-normalized so classes with different support can be compared; consult the source JSON for exact integer counts.

## Reproduce

Install the optional plotting dependency, then run from the project root:

```powershell
python -m pip install -r research/requirements.txt
python research/plot_saved_evaluation.py
```

The plotting script reads the saved evaluation JSON and writes PNG, PDF, and SVG versions to `research/figures/`. It does not rerun the classifier or change the evaluation.

## EasyOCR limitation

No EasyOCR confusion matrix, accuracy, precision, or recall can be produced from the current dataset. The dataset provides reaction-class labels, not reference equation transcriptions. OCR evaluation requires a separate set of image/transcription pairs; see `../docs/OCR_EVALUATION.md`. Do not use the EfficientNet classifier plots as OCR results.
