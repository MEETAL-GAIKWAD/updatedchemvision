"""Create publication-ready figures from the saved complete test evaluation.

Run from the project root with a Python environment that has matplotlib and
numpy installed:
    python research/plot_saved_evaluation.py

These plots are for the experimental EfficientNet-B0 reaction-classifier only;
they are not EasyOCR evaluation figures.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPORT = ROOT / "docs" / "complete_test_evaluation.json"
DEFAULT_OUT = ROOT / "research" / "figures"


def load_report(path: Path) -> dict:
    report = json.loads(path.read_text(encoding="utf-8"))
    required = {"confusion_matrix", "per_class", "accuracy", "top3_accuracy", "macro_f1", "balanced_accuracy"}
    missing = required.difference(report)
    if missing:
        raise ValueError(f"Evaluation report is missing: {', '.join(sorted(missing))}")
    return report


def save_confusion(report: dict, out: Path) -> None:
    confusion = report["confusion_matrix"]
    actuals = sorted(confusion)
    predictions = sorted({pred for row in confusion.values() for pred in row})
    counts = [[int(confusion[actual].get(pred, 0)) for pred in predictions] for actual in actuals]
    supports = [sum(row) for row in counts]
    normalized = [
        [value / support if support else 0.0 for value in row]
        for row, support in zip(counts, supports)
    ]

    width = max(15, 1.15 * len(predictions) + 9)
    height = max(15, .34 * len(actuals) + 5)
    fig, ax = plt.subplots(figsize=(width, height), layout="constrained")
    image = ax.imshow(normalized, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(predictions)), predictions, rotation=55, ha="right", fontsize=8)
    ax.set_yticks(range(len(actuals)), [f"{name}  (n={n})" for name, n in zip(actuals, supports)], fontsize=7.5)
    ax.set_xlabel("Predicted reaction class", fontsize=11, labelpad=10)
    ax.set_ylabel("True reaction class", fontsize=11, labelpad=10)
    ax.set_title(
        "EfficientNet-B0 reaction-classifier confusion matrix\n"
        f"Complete held-out manifest: {report['evaluated']}/{report['total']} images; row-normalized",
        fontsize=13, weight="bold", pad=16,
    )
    for row_index, row in enumerate(counts):
        for col_index, count in enumerate(row):
            if count:
                pct = normalized[row_index][col_index] * 100
                ax.text(col_index, row_index, f"{count}\n{pct:.0f}%", ha="center", va="center",
                        fontsize=7, color="white" if pct >= 55 else "#17324d")
    colorbar = fig.colorbar(image, ax=ax, shrink=.8, pad=.02)
    colorbar.set_label("Fraction of true-class samples", rotation=90, labelpad=12)
    fig.text(.01, .005,
             "Unseen true labels count as incorrect. The source split has class coverage limitations; see research/results.md.",
             fontsize=8, color="#4b5563")
    # The dense labelled matrix remains clearer as high-resolution PNG or
    # vector PDF; avoid producing a needlessly large SVG for this figure.
    for suffix in ("png", "pdf"):
        fig.savefig(out / f"efficientnet_confusion_matrix.{suffix}", dpi=360, bbox_inches="tight")
    plt.close(fig)


def save_metrics(report: dict, out: Path) -> None:
    metrics = [
        ("Top-1 accuracy", report["accuracy"]),
        ("Top-3 accuracy", report["top3_accuracy"]),
        ("Macro F1", report["macro_f1"]),
        ("Balanced accuracy", report["balanced_accuracy"]),
    ]
    fig, ax = plt.subplots(figsize=(9, 5.2), layout="constrained")
    names = [item[0] for item in metrics]
    values = [float(item[1]) * 100 for item in metrics]
    colors = ["#177e68", "#55a6a0", "#d28b32", "#567caa"]
    bars = ax.bar(names, values, color=colors, width=.62)
    ax.set_ylim(0, max(10, max(values) * 1.35))
    ax.set_ylabel("Score (%)")
    ax.set_title("Saved EfficientNet-B0 test metrics", weight="bold", pad=14)
    ax.grid(axis="y", alpha=.22)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", rotation=10)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + .18,
                f"{value:.2f}%", ha="center", va="bottom", fontsize=10, weight="bold")
    ax.text(.99, .98, f"n = {report['evaluated']} of {report['total']} images",
            ha="right", va="top", transform=ax.transAxes, fontsize=9, color="#4b5563")
    for suffix in ("png", "pdf", "svg"):
        fig.savefig(out / f"efficientnet_test_metrics.{suffix}", dpi=360, bbox_inches="tight")
    plt.close(fig)


def save_class_recall(report: dict, out: Path) -> None:
    classes = report["per_class"]
    ordered = sorted(classes, key=lambda name: (classes[name]["recall"], name))
    recall = [float(classes[name]["recall"]) * 100 for name in ordered]
    support = [int(classes[name]["support"]) for name in ordered]
    height = max(12, .30 * len(ordered) + 3)
    fig, ax = plt.subplots(figsize=(10, height), layout="constrained")
    colors = ["#18846c" if value > 0 else "#c7d0d9" for value in recall]
    bars = ax.barh(range(len(ordered)), recall, color=colors, height=.72)
    ax.set_yticks(range(len(ordered)), [f"{name}  (n={n})" for name, n in zip(ordered, support)], fontsize=7.5)
    ax.set_xlabel("Recall (%)")
    ax.set_xlim(0, 100)
    ax.set_title("Per-class recall: EfficientNet-B0", weight="bold", pad=12)
    ax.grid(axis="x", alpha=.22)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, recall):
        if value:
            inside = value >= 94
            ax.text(value - 1.2 if inside else value + .8,
                    bar.get_y() + bar.get_height() / 2, f"{value:.1f}%",
                    ha="right" if inside else "left", va="center", fontsize=7,
                    color="white" if inside else "#27364a")
    fig.text(.01, .005, "Class support is small and 31 of 47 test labels are absent from training.",
             fontsize=8, color="#4b5563")
    for suffix in ("png", "pdf", "svg"):
        fig.savefig(out / f"efficientnet_per_class_recall.{suffix}", dpi=360, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--figure", choices=("all", "confusion", "metrics", "recall"), default="all")
    args = parser.parse_args()
    report = load_report(args.report)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.figure in ("all", "confusion"):
        save_confusion(report, args.out)
    if args.figure in ("all", "metrics"):
        save_metrics(report, args.out)
    if args.figure in ("all", "recall"):
        save_class_recall(report, args.out)
    print(f"Saved research figures to {args.out}")


if __name__ == "__main__":
    main()
