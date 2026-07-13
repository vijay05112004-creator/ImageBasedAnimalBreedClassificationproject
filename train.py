import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from backend.train import train


def main():
    parser = argparse.ArgumentParser(description="Train the SIH livestock EfficientNet classifier.")
    parser.add_argument("--dataset", default=str(ROOT_DIR / "dataset"), help="Dataset root containing cow/ and buffalo/ folders.")
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=16)
    args = parser.parse_args()
    try:
        result = train(args.dataset, args.epochs, args.batch_size)
        print(json.dumps(result, indent=2))
    except (RuntimeError, ValueError) as error:
        raise SystemExit(f"Training stopped: {error}")


if __name__ == "__main__":
    main()
