import argparse
import json
import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from breed_service import predict_breed_details


def predict_image(image_path):
    return predict_breed_details(image_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Predict cattle or buffalo breed from an image.")
    parser.add_argument("image_path")
    args = parser.parse_args()
    print(json.dumps(predict_image(args.image_path), indent=2))
