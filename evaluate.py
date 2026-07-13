import argparse
import json
import sys
from pathlib import Path

from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score

ROOT_DIR = Path(__file__).resolve().parent
ML_DIR = ROOT_DIR / "ml"
BACKEND_DIR = ROOT_DIR / "backend"
for path in (ML_DIR, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from breed_service import predict_breed_details
from dataset_loader import list_image_records


def evaluate(dataset_dir):
    records = list_image_records(dataset_dir)
    y_true = []
    y_pred = []
    rows = []
    for record in records:
        prediction = predict_breed_details(record["path"])
        expected = record["breed"]
        predicted = prediction.get("canonical_breed") or prediction.get("breed")
        y_true.append(expected)
        y_pred.append(predicted)
        rows.append({
            "image": str(record["path"]),
            "expected": expected,
            "predicted": predicted,
            "species": prediction.get("species"),
            "confidence": prediction.get("confidence"),
        })

    labels = sorted(set(y_true) | set(y_pred))
    return {
        "accuracy": round(accuracy_score(y_true, y_pred) * 100, 2),
        "precision_macro": round(precision_score(y_true, y_pred, labels=labels, average="macro", zero_division=0) * 100, 2),
        "recall_macro": round(recall_score(y_true, y_pred, labels=labels, average="macro", zero_division=0) * 100, 2),
        "labels": labels,
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
        "predictions": rows,
    }


def main():
    parser = argparse.ArgumentParser(description="Evaluate the trained livestock classifier.")
    parser.add_argument("--dataset", default="ml/dataset")
    args = parser.parse_args()
    print(json.dumps(evaluate(args.dataset), indent=2))


if __name__ == "__main__":
    main()
