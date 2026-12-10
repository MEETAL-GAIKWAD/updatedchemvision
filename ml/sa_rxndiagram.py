"""SA-RxnDiagram-15k loader and separate fine-grained diagram detector.

The Hub repository currently stores two ZIP archives rather than directly
readable JSON/image files. This module downloads those files into an ignored
local cache, parses the nested per-image COCO-like annotations, and keeps this
structure/text object-detection task separate from ChemVision's reaction classifier.
"""
from __future__ import annotations

import argparse
import collections
import io
import json
import os
import random
import sys
import time
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "ml" / ".cache" / "sa_rxndiagram"
HUB_CACHE = CACHE / "hfhub"
REPORT_DIR = ROOT / "backend" / "models" / "sa_rxndiagram_detector"
REPO_ID = "opendatalab/SA-RxnDiagram-15k"
SPLIT_ARCHIVES = {"train": "train_set.zip", "test": "test_set.zip"}
CATEGORY_NAMES = {1: "structure", 2: "text", 3: "identifier", 4: "supplement"}
DETECTION_CATEGORIES = {1: "structure", 2: "text"}


def archive_path(split: str) -> Path:
    """Download an upstream archive through the Hugging Face Hub cache."""
    if split not in SPLIT_ARCHIVES:
        raise ValueError(f"Unknown split {split!r}; use {tuple(SPLIT_ARCHIVES)}")
    os.environ.setdefault("HF_HOME", str(HUB_CACHE))
    from huggingface_hub import hf_hub_download

    return Path(hf_hub_download(
        repo_id=REPO_ID,
        filename=SPLIT_ARCHIVES[split],
        repo_type="dataset",
        cache_dir=str(HUB_CACHE),
    ))


def load_manifest(archive: Path, split: str) -> dict[str, Any]:
    """Read the ground truth without unpacking the multi-gigabyte image ZIP."""
    expected = f"{split}_set/ground_truth.json"
    with zipfile.ZipFile(archive) as zf:
        if expected not in zf.namelist():
            matches = [n for n in zf.namelist() if n.endswith("/ground_truth.json")]
            if len(matches) != 1:
                raise ValueError(f"Could not identify ground_truth.json in {archive}")
            expected = matches[0]
        return json.loads(zf.read(expected))


def dataset_from_hub(split: str, *, build_arrow_dataset: bool = True):
    """Load the manifest as a Hugging Face Dataset and return it with its ZIP.

    `load_dataset(REPO_ID)` is attempted first because it is the normal Hub API.
    This repo's current files are ZIP archives; if the generic loader cannot
    interpret them, its archive layout is handled explicitly via the Hub API.
    """
    from datasets import Dataset, load_dataset

    # The Hub's generic builder may reject ZIP-only repositories. Keep this
    # optional attempt bounded by the cache and fall back to the repository's
    # actual archive layout on any builder/decoding error.
    if os.environ.get("CHEMVISION_TRY_GENERIC_HF_LOADER") == "1":
        try:
            ds = load_dataset(REPO_ID, cache_dir=str(CACHE / "datasets"))
            if split not in ds:
                raise ValueError(f"Hub dataset has no {split!r} split")
            print(f"Generic Hub features: {ds[split].features}", file=sys.stderr)
        except Exception as exc:
            print(f"Generic load_dataset fallback: {type(exc).__name__}: {exc}", file=sys.stderr)

    archive = archive_path(split)
    manifest = load_manifest(archive, split)
    # Drop parser-only fields and normalize nested records before Arrow schema
    # inference. Source `order` fields mix integers and empty strings.
    ds = None
    if build_arrow_dataset:
        safe_records = []
        for image in manifest.get("images", []):
            safe_boxes = []
            for box in image.get("bboxes") or []:
                safe_boxes.append({
                    "id": int(box.get("id", 0)),
                    "bbox": [float(v) for v in box.get("bbox", [])],
                    "attribute": str(box.get("attribute", "")),
                    "category": str(box.get("category", "")),
                    "category_id": int(box.get("category_id", 0)),
                    "region_id": [str(v) for v in (box.get("region_id") or [])],
                    "text": str(box.get("text", "")),
                })
            safe_records.append({
                "id": int(image.get("id", 0)),
                "class": str(image.get("class", "")),
                "confidence": float(image.get("confidence", 0.0)),
                "bbox": [float(v) for v in image.get("bbox", [])],
                "original_id": int(image.get("original_id", 0)),
                "width": float(image.get("width", 0.0)),
                "height": float(image.get("height", 0.0)),
                "file_name": str(image.get("file_name", "")),
                "bboxes": safe_boxes,
            })
        ds = Dataset.from_list(safe_records)
    return ds, archive


class ReactionDiagramDetectionDataset:
    """Lazy image dataset; annotation boxes are [x, y, width, height]."""

    def __init__(self, archive: Path, split: str, records: list[dict[str, Any]]) -> None:
        self.archive = archive
        self.split = split
        self.records = records
        self._zip: zipfile.ZipFile | None = None
        self._pid: int | None = None

    def __len__(self) -> int:
        return len(self.records)

    def _open_zip(self) -> zipfile.ZipFile:
        pid = os.getpid()
        if self._zip is None or self._pid != pid:
            if self._zip is not None:
                self._zip.close()
            self._zip = zipfile.ZipFile(self.archive)
            self._pid = pid
        return self._zip

    def __getitem__(self, index: int):
        import torch
        from PIL import Image
        from torchvision.transforms.functional import to_tensor

        record = self.records[index]
        with Image.open(io.BytesIO(self._open_zip().read(
            f"{self.split}_set/images/{record['file_name']}"
        ))) as image:
            image = image.convert("RGB")
            width, height = image.size
            boxes, labels = [], []
            for ann in record.get("bboxes") or []:
                label = DETECTION_CATEGORIES.get(int(ann.get("category_id", 0)))
                bbox = ann.get("bbox")
                if label is None or not isinstance(bbox, (list, tuple)) or len(bbox) != 4:
                    continue
                x, y, w, h = (float(v) for v in bbox)
                # Clip imperfect source boxes to image bounds; discard only if
                # clipping leaves no positive area.
                x1, y1 = max(0.0, x), max(0.0, y)
                x2, y2 = min(float(width), x + w), min(float(height), y + h)
                if x2 <= x1 or y2 <= y1:
                    continue
                boxes.append([x1, y1, x2, y2])
                labels.append(int(ann["category_id"]))
            target = {
                "boxes": torch.tensor(boxes, dtype=torch.float32).reshape(-1, 4),
                "labels": torch.tensor(labels, dtype=torch.int64),
                "image_id": torch.tensor([int(record.get("id", index))]),
            }
            return to_tensor(image), target


def collate_detection(batch):
    return tuple(zip(*batch))


def audit_split(split: str, limit: int | None = None) -> dict[str, Any]:
    from PIL import Image, UnidentifiedImageError

    ds, archive = dataset_from_hub(split)
    if archive is None:
        raise RuntimeError("Generic Hub loading succeeded, but ZIP audit requires archive fallback")
    manifest = load_manifest(archive, split)
    categories = {int(c["id"]): c["name"] for c in manifest.get("categories", [])}
    records = manifest.get("images", [])
    records_to_check = records if limit is None else records[:limit]
    counts: collections.Counter[str] = collections.Counter()
    attribute_counts: collections.Counter[str] = collections.Counter()
    category_counts: collections.Counter[str] = collections.Counter()
    issues: list[dict[str, str]] = []
    clipped_boxes = discarded_boxes = decoded = 0
    with zipfile.ZipFile(archive) as zf:
        members = set(zf.namelist())
        for record in records_to_check:
            name = record.get("file_name", "")
            member = f"{split}_set/images/{name}"
            if member not in members:
                issues.append({"image": name, "reason": "missing image in archive"})
                continue
            try:
                with Image.open(io.BytesIO(zf.read(member))) as image:
                    image.verify()
                with Image.open(io.BytesIO(zf.read(member))) as image:
                    width, height = image.size
                    figure_box = record.get("bbox") or []
                    if len(figure_box) == 4:
                        expected_width = float(figure_box[2]) - float(figure_box[0])
                        expected_height = float(figure_box[3]) - float(figure_box[1])
                        if abs(expected_width - float(record.get("width", expected_width))) > 1 or abs(expected_height - float(record.get("height", expected_height))) > 1:
                            counts["dimension_mismatch"] += 1
                    for ann in record.get("bboxes") or []:
                        counts["boxes"] += 1
                        attr = ann.get("attribute", "unknown")
                        attribute_counts[attr] += 1
                        category_counts[str(ann.get("category_id"))] += 1
                        bbox = ann.get("bbox")
                        if not isinstance(bbox, list) or len(bbox) != 4:
                            discarded_boxes += 1
                            continue
                        x, y, w, h = (float(v) for v in bbox)
                        if x < 0 or y < 0 or x + w > width or y + h > height:
                            clipped_boxes += 1
                        if min(width, x + w) <= max(0, x) or min(height, y + h) <= max(0, y):
                            discarded_boxes += 1
                decoded += 1
            except (OSError, ValueError, UnidentifiedImageError, zipfile.BadZipFile) as exc:
                issues.append({"image": name, "reason": f"invalid image: {exc}"})
    return {
        "dataset": REPO_ID,
        "split": split,
        "archive": SPLIT_ARCHIVES[split],
        "hub_dataset_rows": len(ds),
        "huggingface_features": ds.features.to_dict(),
        "manifest_images": len(records),
        "audited_images": len(records_to_check),
        "decoded_images": decoded,
        "boxes_in_audited_images": counts["boxes"],
        "manifest_root_fields": sorted(manifest),
        "top_level_annotation_count": len(manifest.get("annotations", [])),
        "roles_count": len(manifest.get("roles", [])) if isinstance(manifest.get("roles"), list) else None,
        "image_fields": sorted({key for record in records for key in record}),
        "box_fields": sorted({key for record in records for box in (record.get("bboxes") or []) for key in box}),
        "reaction_record_fields": sorted({key for record in records for reaction in (record.get("reactions") or []) for key in reaction}),
        "reaction_records": sum(len(record.get("reactions") or []) for record in records),
        "category_ids": categories,
        "category_counts": {categories.get(int(k), k): v for k, v in category_counts.items()},
        "attribute_counts": dict(sorted(attribute_counts.items())),
        "images_with_inconsistent_figure_extent_metadata": counts["dimension_mismatch"],
        "boxes_clipped_to_image_bounds": clipped_boxes,
        "boxes_discarded_after_clipping": discarded_boxes,
        "issues": issues,
        "dataset_license_card": "CC BY-NC 4.0",
        "annotation_json_license": manifest.get("licenses", []),
        "license_conflict": "Hub card says CC BY-NC 4.0; annotation JSON says CC BY 4.0.",
    }


def _make_model(num_classes: int):
    from torchvision.models.detection import (
        FasterRCNN_MobileNet_V3_Large_320_FPN_Weights,
        fasterrcnn_mobilenet_v3_large_320_fpn,
    )
    from torchvision.models.detection.faster_rcnn import FastRCNNPredictor

    weights = FasterRCNN_MobileNet_V3_Large_320_FPN_Weights.DEFAULT
    model = fasterrcnn_mobilenet_v3_large_320_fpn(weights=weights)
    features = model.roi_heads.box_predictor.cls_score.in_features
    model.roi_heads.box_predictor = FastRCNNPredictor(features, num_classes)
    model.transform.min_size = (640,)
    model.transform.max_size = 1024
    return model


def _split_train_records(records: list[dict[str, Any]], val_fraction: float, seed: int):
    """Deterministic multi-label stratification by box-category presence."""
    buckets: dict[tuple[str, ...], list[int]] = collections.defaultdict(list)
    for i, record in enumerate(records):
        signature = tuple(sorted({
            str(a.get("category_id", "")) for a in record.get("bboxes") or []
            if int(a.get("category_id", 0)) in DETECTION_CATEGORIES
        }))
        buckets[signature].append(i)
    rng = random.Random(seed)
    val_indices: set[int] = set()
    for indices in buckets.values():
        rng.shuffle(indices)
        n_val = max(1, round(len(indices) * val_fraction)) if len(indices) > 1 else 0
        val_indices.update(indices[:n_val])
    train = [r for i, r in enumerate(records) if i not in val_indices]
    val = [r for i, r in enumerate(records) if i in val_indices]
    return train, val


def _detection_metrics(model, dataset, device: str, limit: int | None = None,
                      score_threshold: float = 0.5) -> dict[str, Any]:
    import torch
    from torch.utils.data import DataLoader, Subset

    n = len(dataset) if limit is None else min(limit, len(dataset))
    subset = Subset(dataset, range(n))
    loader = DataLoader(subset, batch_size=1, shuffle=False, num_workers=0, collate_fn=collate_detection)
    counts = {name: {"tp": 0, "fp": 0, "fn": 0} for name in DETECTION_CATEGORIES.values()}
    model.eval()
    with torch.inference_mode():
        for images, targets in loader:
            image = images[0].to(device)
            output = model([image])[0]
            gt = targets[0]
            boxes, labels = gt["boxes"].to(device), gt["labels"].to(device)
            pred_boxes, pred_labels, scores = output["boxes"], output["labels"], output["scores"]
            keep = scores >= score_threshold
            pred_boxes, pred_labels = pred_boxes[keep], pred_labels[keep]
            for cls_id, attr in DETECTION_CATEGORIES.items():
                gi = torch.where(labels == cls_id)[0]
                pi = torch.where(pred_labels == cls_id)[0]
                used: set[int] = set()
                for gidx in gi:
                    best_iou, best_pred = 0.0, None
                    for pidx in pi.tolist():
                        if pidx in used:
                            continue
                        a, b = boxes[gidx], pred_boxes[pidx]
                        xx1, yy1 = torch.maximum(a[:2], b[:2])
                        xx2, yy2 = torch.minimum(a[2:], b[2:])
                        inter = ((xx2 - xx1).clamp(min=0) * (yy2 - yy1).clamp(min=0)).item()
                        union = ((a[2:] - a[:2]).prod() + (b[2:] - b[:2]).prod() - inter).item()
                        iou = inter / union if union > 0 else 0.0
                        if iou > best_iou:
                            best_iou, best_pred = iou, pidx
                    if best_iou >= 0.5 and best_pred is not None:
                        counts[attr]["tp"] += 1
                        used.add(best_pred)
                    else:
                        counts[attr]["fn"] += 1
                counts[attr]["fp"] += max(0, len(pi) - len(used))
    total_tp = sum(v["tp"] for v in counts.values())
    total_fp = sum(v["fp"] for v in counts.values())
    total_fn = sum(v["fn"] for v in counts.values())
    precision = total_tp / (total_tp + total_fp) if total_tp + total_fp else 0.0
    recall = total_tp / (total_tp + total_fn) if total_tp + total_fn else 0.0
    per_category_metrics = {}
    for name, values in counts.items():
        p = values["tp"] / (values["tp"] + values["fp"]) if values["tp"] + values["fp"] else 0.0
        r = values["tp"] / (values["tp"] + values["fn"]) if values["tp"] + values["fn"] else 0.0
        per_category_metrics[name] = {
            **values,
            "precision": p,
            "recall": r,
            "f1": 2 * p * r / (p + r) if p + r else 0.0,
        }
    return {
        "images_evaluated": n,
        "score_threshold": score_threshold,
        "iou_threshold": 0.5,
        "micro_precision": precision,
        "micro_recall": recall,
        "micro_f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "per_category": counts,
        "classification_report": per_category_metrics,
        "detection_error_matrix": {name: {"TP": v["tp"], "FP": v["fp"], "FN": v["fn"]}
                                   for name, v in counts.items()},
    }


def load_detector(checkpoint: Path | None = None, device: str = "cpu"):
    """Load the separate structure/text detector for one-image inference."""
    import torch

    path = checkpoint or REPORT_DIR / "best_model.pth"
    if not path.is_file():
        raise FileNotFoundError(f"Detector checkpoint not found: {path}")
    state = torch.load(path, map_location=device, weights_only=True)
    model = _make_model(int(state["num_classes"]))
    model.load_state_dict(state["model_state"])
    model.to(device).eval()
    return model


def predict_diagram(image_path: str | Path, model=None, device: str = "cpu",
                    score_threshold: float = 0.5) -> list[dict[str, Any]]:
    """Return structure/text boxes and confidences for an image."""
    import torch
    from PIL import Image
    from torchvision.transforms.functional import to_tensor

    model = model or load_detector(device=device)
    with Image.open(image_path) as im:
        width, height = im.size
        tensor = to_tensor(im.convert("RGB")).to(device)
    with torch.inference_mode():
        result = model([tensor])[0]
    detections = []
    for box, label, score in zip(result["boxes"], result["labels"], result["scores"]):
        confidence = float(score.item())
        class_id = int(label.item())
        if confidence < score_threshold or class_id not in DETECTION_CATEGORIES:
            continue
        x1, y1, x2, y2 = [float(v) for v in box.tolist()]
        detections.append({
            "category": DETECTION_CATEGORIES[class_id],
            "confidence": round(confidence, 4),
            "bbox_xyxy": [round(max(0.0, x1), 2), round(max(0.0, y1), 2),
                          round(min(float(width), x2), 2), round(min(float(height), y2), 2)],
        })
    return detections


def train(args) -> None:
    import torch
    from torch.utils.data import DataLoader, Subset

    if args.epochs < 1 or args.batch_size != 1:
        raise ValueError("Use --epochs >= 1 and batch size 1 (safe for variable image sizes)")
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    ds, train_archive = dataset_from_hub("train", build_arrow_dataset=False)
    train_manifest = load_manifest(train_archive, "train")
    train_records, val_records = _split_train_records(train_manifest["images"], args.val_fraction, args.seed)
    random.Random(args.seed).shuffle(train_records)
    if args.max_train_samples:
        train_records = train_records[:args.max_train_samples]
    if args.max_val_samples:
        val_records = val_records[:args.max_val_samples]
    train_ds = ReactionDiagramDetectionDataset(train_archive, "train", train_records)
    val_ds = ReactionDiagramDetectionDataset(train_archive, "train", val_records)
    device = "cuda" if args.device == "auto" and torch.cuda.is_available() else args.device
    if device == "auto":
        device = "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but unavailable")

    model = _make_model(len(DETECTION_CATEGORIES) + 1).to(device)
    optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=args.lr, weight_decay=1e-4)
    loader_generator = torch.Generator().manual_seed(args.seed)
    train_loader = DataLoader(train_ds, batch_size=1, shuffle=True, num_workers=0,
                              collate_fn=collate_detection, generator=loader_generator)
    out_dir = REPORT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    history: list[dict[str, Any]] = []
    best_f1 = -1.0
    patience_left = args.patience
    best_path = out_dir / "best_model.pth"
    latest_path = out_dir / "last_checkpoint.pth"
    history_path = out_dir / "training_history.json"
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)
    start_epoch = 1
    if args.resume and latest_path.exists():
        state = torch.load(latest_path, map_location=device, weights_only=True)
        model.load_state_dict(state["model_state"])
        optimizer.load_state_dict(state["optimizer_state"])
        start_epoch = int(state["epoch"]) + 1
        saved_schedule = state.get("scheduler_state", {})
        if args.epochs > int(saved_schedule.get("T_max", args.epochs)):
            # Extend a run with a fresh low-rate cosine schedule while keeping
            # the trained model and AdamW moments from the latest checkpoint.
            for group in optimizer.param_groups:
                group["lr"] = args.lr * 0.5
            scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
                optimizer, T_max=max(1, args.epochs - start_epoch + 1), eta_min=args.lr * 0.01
            )
        else:
            scheduler.load_state_dict(saved_schedule)
        if "loader_generator_state" in state:
            loader_generator.set_state(state["loader_generator_state"])
        best_f1 = float(state["best_val_micro_f1"])
        patience_left = int(state["patience_left"])
        history = state["history"]
        print(f"Resuming at epoch {start_epoch}", flush=True)
    else:
        history = []
    for epoch in range(start_epoch, args.epochs + 1):
        started = time.time()
        model.train()
        loss_sum = 0.0
        seen = 0
        for images, targets in train_loader:
            images = [image for image in images]
            targets = [{k: v.to(device) for k, v in target.items()} for target in targets]
            losses = model(images, targets)
            loss = sum(losses.values())
            if not torch.isfinite(loss):
                continue
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            optimizer.step()
            loss_sum += float(loss.detach().cpu())
            seen += 1
        if not seen:
            raise RuntimeError("No valid batches were trained")
        validation = _detection_metrics(model, val_ds, device)
        row = {"epoch": epoch, "train_loss": loss_sum / seen, "train_images": seen,
               "validation": validation, "seconds": time.time() - started}
        history.append(row)
        print(json.dumps(row), flush=True)
        score = validation["micro_f1"]
        if score > best_f1:
            best_f1, patience_left = score, args.patience
            torch.save({"model_state": model.state_dict(), "num_classes": len(DETECTION_CATEGORIES) + 1,
                        "categories": DETECTION_CATEGORIES, "epoch": epoch, "val_micro_f1": score}, best_path)
        else:
            patience_left -= 1
        scheduler.step()
        torch.save({"model_state": model.state_dict(), "optimizer_state": optimizer.state_dict(),
                    "scheduler_state": scheduler.state_dict(), "epoch": epoch,
                    "best_val_micro_f1": best_f1, "patience_left": patience_left,
                    "loader_generator_state": loader_generator.get_state(),
                    "history": history}, latest_path)
        history_path.write_text(json.dumps({
            "dataset": REPO_ID, "train_archive_images": len(train_manifest["images"]),
            "train_used": len(train_ds), "validation_used": len(val_ds),
            "device": device, "architecture": "Faster R-CNN MobileNetV3-Large FPN, input min 640/max 1024",
            "categories": DETECTION_CATEGORIES, "batch_size": 1, "seed": args.seed,
            "history": history, "best_val_micro_f1": best_f1,
            "selection_metric": "validation micro F1 at IoU 0.5 / score 0.5",
        }, indent=2), encoding="utf-8")
        if patience_left <= 0:
            break
    (out_dir / "training_history.json").write_text(json.dumps({
        "dataset": REPO_ID, "train_archive_images": len(train_manifest["images"]),
        "train_used": len(train_ds), "validation_used": len(val_ds),
        "device": device, "architecture": "Faster R-CNN MobileNetV3-Large FPN, min size 640/max size 1024",
        "batch_size": 1, "seed": args.seed, "history": history, "best_val_micro_f1": best_f1,
        "selection_metric": "validation micro F1 at IoU 0.5 / score 0.5",
    }, indent=2), encoding="utf-8")
    # Evaluate exactly once on the untouched upstream test split after selecting
    # the best validation checkpoint. The upstream test set never enters train.
    test_archive = archive_path("test")
    test_manifest = load_manifest(test_archive, "test")
    test_ds = ReactionDiagramDetectionDataset(test_archive, "test", test_manifest["images"])
    ckpt = torch.load(best_path, map_location=device, weights_only=True)
    best_model = _make_model(ckpt["num_classes"]).to(device)
    best_model.load_state_dict(ckpt["model_state"])
    metrics = _detection_metrics(best_model, test_ds, device, args.max_test_samples, args.score_threshold)
    (out_dir / "test_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (out_dir / "test_classification_report.json").write_text(
        json.dumps(metrics["classification_report"], indent=2), encoding="utf-8"
    )
    (out_dir / "test_detection_error_matrix.json").write_text(
        json.dumps(metrics["detection_error_matrix"], indent=2), encoding="utf-8"
    )
    print("TEST", json.dumps(metrics), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    audit = sub.add_parser("audit", help="Download and validate a dataset split")
    audit.add_argument("--split", choices=("train", "test"), required=True)
    audit.add_argument("--limit", type=int, default=None, help="Audit only first N images")
    fit = sub.add_parser("train", help="Train separate structure/text diagram detector")
    fit.add_argument("--epochs", type=int, default=15)
    fit.add_argument("--batch-size", type=int, default=1)
    fit.add_argument("--lr", type=float, default=2e-4)
    fit.add_argument("--patience", type=int, default=4)
    fit.add_argument("--val-fraction", type=float, default=0.1)
    fit.add_argument("--seed", type=int, default=42)
    fit.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    fit.add_argument("--max-train-samples", type=int, default=None)
    fit.add_argument("--max-val-samples", type=int, default=None)
    fit.add_argument("--max-test-samples", type=int, default=None)
    fit.add_argument("--score-threshold", type=float, default=0.5,
                     help="Detection confidence threshold for final test metrics")
    fit.add_argument("--resume", action="store_true", help="Resume from last_checkpoint.pth")
    args = parser.parse_args()
    if args.command == "audit":
        report = audit_split(args.split, args.limit)
        out = ROOT / "docs" / f"sa_rxndiagram_{args.split}_audit.json"
        out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({k: v for k, v in report.items() if k != "issues"}, indent=2, ensure_ascii=False))
        print(f"Report written: {out}")
    else:
        train(args)


if __name__ == "__main__":
    main()
