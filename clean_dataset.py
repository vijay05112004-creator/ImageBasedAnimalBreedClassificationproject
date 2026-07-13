import argparse
import json
import shutil
from pathlib import Path

import cv2
import numpy as np

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def image_paths(dataset_dir: Path):
    for path in dataset_dir.rglob("*"):
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS and "_rejected_clean_dataset" not in path.parts:
            yield path


def edge_density(gray: np.ndarray) -> float:
    edges = cv2.Canny(gray, 80, 180)
    return float(np.count_nonzero(edges)) / float(edges.size)


def color_count(image: np.ndarray) -> int:
    small = cv2.resize(image, (96, 96), interpolation=cv2.INTER_AREA)
    quantized = (small // 32).reshape(-1, 3)
    return int(np.unique(quantized, axis=0).shape[0])


def text_like_regions(gray: np.ndarray) -> int:
    threshold = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 31, 15)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (18, 3))
    connected = cv2.morphologyEx(threshold, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(connected, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    count = 0
    height, width = gray.shape[:2]
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area_ratio = (w * h) / float(width * height)
        if w > 35 and 4 <= h <= 80 and area_ratio < 0.12:
            count += 1
    return count


def reject_reasons(path: Path) -> list[str]:
    image = cv2.imread(str(path))
    if image is None or image.size == 0:
        return ["corrupt_or_unreadable"]

    height, width = image.shape[:2]
    if min(height, width) < 160:
        return ["too_small"]

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    reasons = []
    aspect_ratio = max(width, height) / max(1, min(width, height))
    edges = edge_density(gray)
    colors = color_count(image)
    text_regions = text_like_regions(gray)
    saturation = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)[:, :, 1]
    high_saturation_ratio = float(np.count_nonzero(saturation > 180)) / float(saturation.size)

    if aspect_ratio > 2.4:
        reasons.append("poster_or_banner_aspect_ratio")
    if text_regions >= 8:
        reasons.append("text_heavy_or_screenshot")
    if edges > 0.18 and text_regions >= 4:
        reasons.append("screenshot_or_poster")
    if colors < 18 and edges > 0.09:
        reasons.append("drawing_logo_or_graphic")
    if high_saturation_ratio > 0.55 and colors < 45:
        reasons.append("poster_or_synthetic_graphic")

    return reasons


def quarantine_path(dataset_dir: Path, reject_dir: Path, image_path: Path) -> Path:
    relative = image_path.relative_to(dataset_dir)
    target = reject_dir / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def clean_dataset(dataset_dir: str | Path, delete: bool = False, dry_run: bool = False) -> dict:
    dataset_path = Path(dataset_dir).resolve()
    if not dataset_path.exists():
        raise ValueError(f"Dataset directory does not exist: {dataset_path}")

    reject_dir = dataset_path / "_rejected_clean_dataset"
    report = {"dataset": str(dataset_path), "deleted": delete, "dry_run": dry_run, "rejected": [], "kept": 0}

    for image_path in image_paths(dataset_path):
        reasons = reject_reasons(image_path)
        if not reasons:
            report["kept"] += 1
            continue

        item = {"path": str(image_path), "reasons": reasons}
        if not dry_run:
            if delete:
                image_path.unlink()
                item["action"] = "deleted"
            else:
                target = quarantine_path(dataset_path, reject_dir, image_path)
                shutil.move(str(image_path), str(target))
                item["action"] = "quarantined"
                item["target"] = str(target)
        else:
            item["action"] = "would_delete" if delete else "would_quarantine"
        report["rejected"].append(item)

    report_path = dataset_path / "clean_dataset_report.json"
    if not dry_run:
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    report["report_path"] = str(report_path)
    return report


def main():
    parser = argparse.ArgumentParser(description="Remove non-livestock dataset images using OpenCV heuristics.")
    parser.add_argument("--dataset", default="dataset", help="Dataset root containing buffalo/ and cow/ folders.")
    parser.add_argument("--delete", action="store_true", help="Permanently delete rejected files instead of quarantining them.")
    parser.add_argument("--dry-run", action="store_true", help="Only report what would be removed.")
    args = parser.parse_args()
    print(json.dumps(clean_dataset(args.dataset, delete=args.delete, dry_run=args.dry_run), indent=2))


if __name__ == "__main__":
    main()
