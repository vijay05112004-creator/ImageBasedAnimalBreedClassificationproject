import hashlib
import json
import logging
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

try:
    import cv2
except Exception:  # pragma: no cover - Pillow fallback handles environments without OpenCV.
    cv2 = None
from PIL import Image
from sklearn.model_selection import train_test_split

LOGGER = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET_DIR = ROOT_DIR / "dataset"
DEFAULT_METADATA_SOURCE = BACKEND_DIR / "breed_metadata.json"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
IGNORED_FILENAMES = {".gitkeep", "desktop.ini", "thumbs.db"}
ANIMAL_FOLDERS = {"buffalo": "Buffalo", "cow": "Cow"}
MIN_IMAGES_PER_CLASS = 20
SEED = 42


@dataclass(frozen=True)
class ImageRecord:
    path: Path
    animal: str
    breed: str
    class_name: str

    @property
    def species(self) -> str:
        return self.animal


def normalize_token(value: str) -> str:
    return " ".join(value.replace("_", " ").replace("-", " ").split()).lower()


def display_name(folder_name: str) -> str:
    return " ".join(part.capitalize() for part in normalize_token(folder_name).split())


def class_name(animal_folder: str, breed_folder: str) -> str:
    return f"{animal_folder.lower()}/{breed_folder.strip()}"


def is_hidden_or_ignored(path: Path) -> bool:
    return any(part.startswith(".") for part in path.parts) or path.name.lower() in IGNORED_FILENAMES


def image_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_valid_image(path: Path) -> bool:
    if cv2 is not None:
        try:
            image = cv2.imread(str(path))
        except cv2.error:
            return False
        return image is not None and image.size > 0
    try:
        with Image.open(path) as image:
            image.verify()
        return True
    except Exception:
        return False


def load_base_metadata() -> dict:
    if not DEFAULT_METADATA_SOURCE.exists():
        return {}
    with DEFAULT_METADATA_SOURCE.open("r", encoding="utf-8") as file:
        raw = json.load(file)

    metadata = {}
    for key, value in raw.items():
        if isinstance(value, dict):
            metadata[normalize_token(key)] = dict(value)
    return metadata


def enrich_metadata(item: dict, animal: str, breed: str, index: int, image_count: int) -> dict:
    scientific = {"Buffalo": "Bubalus bubalis", "Cow": "Bos indicus"}
    item = dict(item)
    item.update(
        {
            "index": index,
            "breed": breed,
            "animal": animal,
            "species": animal,
            "number_of_images": image_count,
        }
    )
    item.setdefault("origin", "India")
    item.setdefault("native_state", item.get("origin", "India"))
    item.setdefault("milk_yield", "Unknown")
    item.setdefault("description", f"{breed} is a {animal.lower()} breed detected from the dataset folder structure.")
    item.setdefault("characteristics", ["Dataset-driven classification", f"{animal} profile", "Side-view images recommended"])
    item.setdefault("facts", item.get("interesting_facts", []))
    item.setdefault("interesting_facts", item.get("facts", []))
    item.setdefault("scientific_name", scientific.get(animal, "Unknown"))
    item.setdefault("breed_image", f"/static/breeds/{breed.replace(' ', '_')}.jpg")
    return item


def ensure_dataset_structure(dataset_dir: str | Path = DEFAULT_DATASET_DIR) -> Path:
    dataset_path = Path(dataset_dir)
    for animal_folder in ANIMAL_FOLDERS:
        (dataset_path / animal_folder).mkdir(parents=True, exist_ok=True)
    return dataset_path


def list_image_records(dataset_dir: str | Path = DEFAULT_DATASET_DIR) -> list[ImageRecord]:
    dataset_path = ensure_dataset_structure(dataset_dir)
    records: list[ImageRecord] = []
    seen_hashes: set[str] = set()
    skipped = Counter()

    for animal_folder, animal in ANIMAL_FOLDERS.items():
        animal_path = dataset_path / animal_folder
        if not animal_path.exists():
            continue
        for breed_path in sorted(path for path in animal_path.iterdir() if path.is_dir() and not is_hidden_or_ignored(path)):
            breed = display_name(breed_path.name)
            label = class_name(animal_folder, breed_path.name)
            for image_path in sorted(breed_path.rglob("*")):
                if not image_path.is_file() or is_hidden_or_ignored(image_path):
                    skipped["ignored"] += 1
                    continue
                if image_path.suffix.lower() not in IMAGE_EXTENSIONS:
                    skipped["unsupported_extension"] += 1
                    continue
                if not is_valid_image(image_path):
                    skipped["corrupt"] += 1
                    LOGGER.warning("Ignoring corrupt image: %s", image_path)
                    continue
                digest = image_hash(image_path)
                if digest in seen_hashes:
                    skipped["duplicate"] += 1
                    continue
                seen_hashes.add(digest)
                records.append(ImageRecord(path=image_path, animal=animal, breed=breed, class_name=label))

    if skipped:
        LOGGER.info("Image cleaning skipped files: %s", dict(skipped))
    if not records:
        raise ValueError(f"No training images found in {dataset_path}. Add images under dataset/buffalo/<breed>/ or dataset/cow/<breed>/.")
    return records


def validate_records(records: list[ImageRecord]) -> None:
    counts = Counter(record.class_name for record in records)
    print("\nBreed Name | Animal Type | Image Count")
    print("-" * 44)
    for label in sorted(counts):
        sample = next(record for record in records if record.class_name == label)
        warning = "  WARNING: fewer than 20 images" if counts[label] < MIN_IMAGES_PER_CLASS else ""
        print(f"{sample.breed:<18} {sample.animal:<12} {counts[label]:>5} images{warning}")

    if len(counts) < 2:
        raise ValueError("Training needs at least two breed folders with valid images.")


def split_records(records: list[ImageRecord]) -> tuple[list[ImageRecord], list[ImageRecord], list[ImageRecord]]:
    validate_records(records)
    labels = [record.class_name for record in records]
    stratify = labels if min(labels.count(label) for label in set(labels)) >= 3 else None
    train_records, temp_records = train_test_split(records, test_size=0.30, random_state=SEED, stratify=stratify)
    temp_labels = [record.class_name for record in temp_records]
    temp_stratify = temp_labels if len(set(temp_labels)) > 1 and min(temp_labels.count(label) for label in set(temp_labels)) >= 2 else None
    val_records, test_records = train_test_split(temp_records, test_size=0.50, random_state=SEED, stratify=temp_stratify)
    return train_records, val_records, test_records


def build_metadata(records: list[ImageRecord], classes: list[str]) -> dict:
    base = load_base_metadata()
    counts = Counter(record.class_name for record in records)
    samples = {record.class_name: record for record in records}
    class_items = []
    by_class = {}
    by_breed = {}

    for index, label in enumerate(classes):
        record = samples[label]
        item = enrich_metadata(base.get(normalize_token(record.breed), {}), record.animal, record.breed, index, counts[label])
        item["class_name"] = label
        class_items.append(item)
        by_class[label] = item
        by_breed[record.breed] = item

    return {"classes": class_items, "by_class": by_class, "by_breed": by_breed}


def write_metadata(output_path: str | Path, records: list[ImageRecord], classes: list[str]) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(build_metadata(records, classes), indent=2), encoding="utf-8")
    return path
