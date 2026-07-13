import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from breed_service import predict_breed_details


def main():
    parser = argparse.ArgumentParser(description="Predict species and breed for one livestock image.")
    parser.add_argument("image_path")
    args = parser.parse_args()
    print(json.dumps(predict_breed_details(args.image_path), indent=2))


if __name__ == "__main__":
    main()
