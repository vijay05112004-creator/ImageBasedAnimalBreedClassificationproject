import argparse
import json
import logging
from datetime import datetime
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from dataset_loader import DEFAULT_METADATA_SOURCE, IMAGE_EXTENSIONS, is_valid_image, normalize_token
from preprocess import IMAGE_SIZE

LOGGER = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET_DIR = ROOT_DIR / "dataset"
MODEL_DIR = BACKEND_DIR / "models"
MODEL_PATH = MODEL_DIR / "breed_classifier.keras"
BEST_MODEL_PATH = MODEL_DIR / "best_model.keras"
SPECIES_MODEL_PATH = MODEL_DIR / "species_classifier.keras"
ENCODER_PATH = MODEL_DIR / "label_encoder.pkl"
LABEL_MAPPING_PATH = MODEL_DIR / "label_mapping.json"
METADATA_PATH = MODEL_DIR / "breed_metadata.json"
HISTORY_PATH = MODEL_DIR / "training_history.json"
REPORT_PATH = MODEL_DIR / "classification_report.json"
CONFUSION_MATRIX_PATH = MODEL_DIR / "confusion_matrix.json"
DATASET_AUDIT_PATH = MODEL_DIR / "dataset_audit.json"
TENSORBOARD_DIR = BACKEND_DIR / "logs" / "tensorboard"
SEED = 42
BATCH_SIZE = 16
EPOCHS = 15
ANIMAL_FOLDERS = {"buffalo": "Buffalo", "cow": "Cow"}
SCIENTIFIC_NAMES = {"Buffalo": "Bubalus bubalis", "Cow": "Bos indicus"}
CONFIDENCE_THRESHOLD = 0.0


@dataclass(frozen=True)
class BreedRecord:
    path: Path
    animal: str
    breed: str
    class_name: str


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def display_name(value: str) -> str:
    return " ".join(part.capitalize() for part in normalize_token(value).split())


def breed_class_name(folder_name: str) -> str:
    return normalize_token(folder_name).replace(" ", "_")


def load_seed_metadata() -> dict:
    if not DEFAULT_METADATA_SOURCE.exists():
        return {}
    try:
        raw = json.loads(DEFAULT_METADATA_SOURCE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        LOGGER.warning("Could not read seed metadata from %s", DEFAULT_METADATA_SOURCE)
        return {}

    items = raw.get("by_class", raw) if isinstance(raw, dict) else {}
    metadata = {}
    for key, value in items.items():
        if not isinstance(value, dict):
            continue
        token_keys = {normalize_token(str(key)).replace(" ", "_")}
        if value.get("breed"):
            token_keys.add(breed_class_name(str(value["breed"])))
        for token in token_keys:
            metadata[token] = dict(value)
    return metadata


def discover_records(dataset_dir: str | Path = DEFAULT_DATASET_DIR) -> list[BreedRecord]:
    dataset_path = Path(dataset_dir)
    records: list[BreedRecord] = []

    for animal_folder, animal in ANIMAL_FOLDERS.items():
        animal_path = dataset_path / animal_folder
        if not animal_path.exists():
            LOGGER.warning("Dataset animal folder missing: %s", animal_path)
            continue
        for breed_path in sorted(path for path in animal_path.iterdir() if path.is_dir() and not path.name.startswith(".")):
            class_name = breed_class_name(breed_path.name)
            breed = display_name(breed_path.name)
            for image_path in sorted(breed_path.rglob("*")):
                if not image_path.is_file() or image_path.suffix.lower() not in IMAGE_EXTENSIONS:
                    continue
                if not is_valid_image(image_path):
                    LOGGER.warning("Skipping corrupt image: %s", image_path)
                    continue
                records.append(BreedRecord(image_path, animal, breed, class_name))

    if not records:
        raise ValueError(f"No valid images found under {dataset_path}/buffalo/<breed> or {dataset_path}/cow/<breed>.")
    class_animals = {}
    for record in records:
        previous = class_animals.setdefault(record.class_name, record.animal)
        if previous != record.animal:
            raise ValueError(f"Breed folder '{record.class_name}' appears under both {previous} and {record.animal}. Rename one folder.")
    if len(class_animals) < 2:
        raise ValueError("Training needs at least two breed folders.")
    return records


def audit_dataset_integrity(dataset_dir: str | Path = DEFAULT_DATASET_DIR) -> dict:
    dataset_path = Path(dataset_dir)
    misplaced_images = []
    suspicious_images = []
    counts = Counter()
    supported_images = 0

    species_tokens = {
        "cow": "Cow",
        "cattle": "Cow",
        "bos": "Cow",
        "buffalo": "Buffalo",
        "bhains": "Buffalo",
        "bubalus": "Buffalo",
    }

    for image_path in sorted(dataset_path.rglob("*")):
        if not image_path.is_file() or image_path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue
        supported_images += 1
        relative_parts = image_path.relative_to(dataset_path).parts
        top_folder = relative_parts[0].lower() if relative_parts else ""
        expected_species = ANIMAL_FOLDERS.get(top_folder)
        filename_token = normalize_token(image_path.stem)
        hinted_species = sorted({species for token, species in species_tokens.items() if token in filename_token.split() or token in filename_token})

        if expected_species:
            counts[expected_species] += 1
        else:
            misplaced_images.append(
                {
                    "path": str(image_path),
                    "reason": "Image is not under dataset/cow/ or dataset/buffalo/.",
                    "hinted_species": hinted_species,
                }
            )
            continue

        if hinted_species and expected_species not in hinted_species:
            suspicious_images.append(
                {
                    "path": str(image_path),
                    "folder_species": expected_species,
                    "filename_hint": hinted_species,
                    "reason": "Filename/path text suggests the opposite species. Review visually before training.",
                }
            )

    audit = {
        "dataset": str(dataset_path),
        "total_supported_images": supported_images,
        "counts_by_species_folder": dict(sorted(counts.items())),
        "misplaced_images": misplaced_images,
        "suspicious_images": suspicious_images,
        "ok": not misplaced_images,
    }
    DATASET_AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATASET_AUDIT_PATH.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    if misplaced_images:
        LOGGER.warning("Dataset audit found %s misplaced images. See %s", len(misplaced_images), DATASET_AUDIT_PATH)
    if suspicious_images:
        LOGGER.warning("Dataset audit found %s filename-suspicious images. See %s", len(suspicious_images), DATASET_AUDIT_PATH)
    return audit


def split_records(records: list[BreedRecord], label_attr: str = "class_name") -> tuple[list[BreedRecord], list[BreedRecord], list[BreedRecord]]:
    labels = [getattr(record, label_attr) for record in records]
    counts = Counter(labels)
    stratify = labels if min(counts.values()) >= 3 else None
    train_records, temp_records = train_test_split(records, test_size=0.20, random_state=SEED, stratify=stratify)
    temp_labels = [getattr(record, label_attr) for record in temp_records]
    temp_counts = Counter(temp_labels)
    temp_stratify = temp_labels if len(temp_counts) > 1 and min(temp_counts.values()) >= 2 else None
    val_records, test_records = train_test_split(temp_records, test_size=0.50, random_state=SEED, stratify=temp_stratify)
    return train_records, val_records, test_records


def build_metadata(records: list[BreedRecord], classes: list[str], training_date: str | None = None) -> dict:
    seed_metadata = load_seed_metadata()
    counts = Counter(record.class_name for record in records)
    samples = {record.class_name: record for record in records}
    by_class = {}

    for class_name in classes:
        record = samples[class_name]
        item = dict(seed_metadata.get(class_name, {}))
        item.update(
            {
                "animal": record.animal,
                "species": record.animal,
                "breed": record.breed,
                "class_name": class_name,
                "number_of_images": counts[class_name],
            }
        )
        item.setdefault("origin", "India")
        item.setdefault("native_state", "India")
        item.setdefault("milk_yield", "Unknown")
        item.setdefault("average_weight", "Unknown")
        item.setdefault("average_male_weight", item.get("average_weight", "Unknown"))
        item.setdefault("average_female_weight", item.get("average_weight", "Unknown"))
        item.setdefault("height", "Unknown")
        item.setdefault("climate", "Tropical")
        item.setdefault("purpose", "Milk")
        item.setdefault("government_recognition", "Recognized from the project dataset taxonomy")
        item.setdefault("scientific_name", SCIENTIFIC_NAMES.get(record.animal, "Unknown"))
        item.setdefault("description", f"{record.breed} is an Indian {record.animal.lower()} breed identified from the dataset.")
        item.setdefault("characteristics", [f"{record.animal} breed", "Dataset-discovered class", "Clear side-view images improve accuracy"])
        item.setdefault("facts", item.get("interesting_facts") or [f"{record.breed} images are available in the {record.animal.lower()} dataset folder."])
        item.setdefault("interesting_facts", item["facts"])
        by_class[class_name] = item

    return {
        "training_date": training_date or datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "num_classes": len(classes),
        "backbone": "EfficientNetB3",
        "by_class": by_class,
        "classes": [by_class[class_name] for class_name in classes],
        "by_breed": {item["breed"]: item for item in by_class.values()},
    }


def write_metadata(records: list[BreedRecord], classes: list[str], training_date: str | None = None) -> dict:
    metadata = build_metadata(records, classes, training_date)
    METADATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def import_tensorflow():
    try:
        import tensorflow as tf
    except Exception as error:
        raise RuntimeError("TensorFlow is required for training. Install backend requirements first.") from error

    for gpu in tf.config.list_physical_devices("GPU"):
        try:
            tf.config.experimental.set_memory_growth(gpu, True)
        except Exception as error:
            LOGGER.warning("Could not enable memory growth for %s: %s", gpu, error)
    return tf


def make_dataset(tf, records: list[BreedRecord], encoder: LabelEncoder, batch_size: int, training: bool, label_attr: str):
    paths = [str(record.path) for record in records]
    labels = encoder.transform([getattr(record, label_attr) for record in records]).astype(np.int32)
    dataset = tf.data.Dataset.from_tensor_slices((paths, labels))

    def load_image(path, label):
        image_bytes = tf.io.read_file(path)
        image = tf.io.decode_image(image_bytes, channels=3, expand_animations=False)
        image.set_shape([None, None, 3])
        image = tf.image.resize(image, IMAGE_SIZE, method="bilinear")
        image = tf.cast(image, tf.float32)
        return image, label

    if training:
        dataset = dataset.shuffle(len(paths), seed=SEED, reshuffle_each_iteration=True)
    return dataset.map(load_image, num_parallel_calls=tf.data.AUTOTUNE).batch(batch_size).prefetch(tf.data.AUTOTUNE)


def build_model(tf, number_of_classes: int, name: str):
    inputs = tf.keras.Input(shape=(IMAGE_SIZE[0], IMAGE_SIZE[1], 3), name="image")
    x = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.08),
            tf.keras.layers.RandomTranslation(0.08, 0.08),
            tf.keras.layers.RandomZoom(0.15),
            tf.keras.layers.RandomContrast(0.18),
            tf.keras.layers.RandomBrightness(0.12),
        ],
        name="augmentation",
    )(inputs)
    x = tf.keras.applications.efficientnet.preprocess_input(x)
    backbone = tf.keras.applications.EfficientNetB3(include_top=False, weights="imagenet", input_tensor=x)
    backbone.trainable = False
    x = tf.keras.layers.GlobalAveragePooling2D()(backbone.output)
    x = tf.keras.layers.Dropout(0.35)(x)
    x = tf.keras.layers.Dense(512, activation="relu")(x)
    x = tf.keras.layers.Dropout(0.25)(x)
    outputs = tf.keras.layers.Dense(number_of_classes, activation="softmax", name="breed", dtype="float32")(x)
    model = tf.keras.Model(inputs, outputs, name=name)
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model, backbone


def callbacks(tf, model_path: Path):
    TENSORBOARD_DIR.mkdir(parents=True, exist_ok=True)
    return [
        tf.keras.callbacks.ModelCheckpoint(model_path, monitor="val_accuracy", save_best_only=True, mode="max", verbose=1),
        tf.keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=4, mode="max", restore_best_weights=True, verbose=1),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.3, patience=2, min_lr=1e-6, verbose=1),
        tf.keras.callbacks.TensorBoard(log_dir=str(TENSORBOARD_DIR), histogram_freq=0),
    ]


def fine_tune_model(tf, model, backbone, train_ds, val_ds, model_path: Path, epochs: int):
    if epochs <= 1:
        return None
    backbone.trainable = True
    for layer in backbone.layers[:-40]:
        layer.trainable = False
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-5), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model.fit(train_ds, validation_data=val_ds, epochs=max(2, epochs // 3), callbacks=callbacks(tf, model_path), verbose=1)


def evaluate_accuracy(model, dataset) -> float:
    metrics = model.evaluate(dataset, verbose=0, return_dict=True)
    return float(metrics.get("accuracy", 0.0)) * 100.0


def save_encoder(records: list[BreedRecord], breed_encoder: LabelEncoder, species_encoder: LabelEncoder) -> dict:
    samples = {record.class_name: record for record in records}
    class_to_animal = {class_name: samples[class_name].animal for class_name in breed_encoder.classes_}
    class_to_breed = {class_name: samples[class_name].breed for class_name in breed_encoder.classes_}
    class_to_animal.update({samples[class_name].breed: samples[class_name].animal for class_name in breed_encoder.classes_})
    class_to_breed.update({samples[class_name].breed: samples[class_name].breed for class_name in breed_encoder.classes_})
    mapping = {
        "species": {int(index): str(label) for index, label in enumerate(species_encoder.classes_)},
        "breed": {int(index): str(label) for index, label in enumerate(breed_encoder.classes_)},
        "class_to_animal": class_to_animal,
        "class_to_breed": class_to_breed,
    }
    joblib.dump(
        {
            "label_encoder": breed_encoder,
            "breed_encoder": breed_encoder,
            "species_encoder": species_encoder,
            "label_mapping": mapping,
            "class_to_animal": class_to_animal,
            "class_to_breed": class_to_breed,
            "image_size": list(IMAGE_SIZE),
            "backbone": "EfficientNetB3",
            "confidence_threshold": CONFIDENCE_THRESHOLD,
            "model_path": str(MODEL_PATH),
            "metadata_path": str(METADATA_PATH),
        },
        ENCODER_PATH,
    )
    LABEL_MAPPING_PATH.write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    LOGGER.info("Training label mapping: %s", json.dumps(mapping, indent=2))
    print("Training label mapping:")
    print(json.dumps(mapping, indent=2))
    return mapping


def evaluate_split(model, dataset, encoder: LabelEncoder, records: list[BreedRecord], label_attr: str) -> dict:
    y_true = encoder.transform([getattr(record, label_attr) for record in records]).astype(np.int32)
    scores = model.predict(dataset, verbose=0)
    y_pred = np.argmax(scores, axis=1)
    labels = list(range(len(encoder.classes_)))
    report = classification_report(y_true, y_pred, labels=labels, target_names=encoder.classes_, zero_division=0, output_dict=True)
    matrix = confusion_matrix(y_true, y_pred, labels=labels).tolist()
    per_class_accuracy = {}
    for index, label in enumerate(encoder.classes_):
        mask = y_true == index
        per_class_accuracy[str(label)] = float(accuracy_score(y_true[mask], y_pred[mask]) * 100.0) if np.any(mask) else 0.0
    return {
        "overall_accuracy": float(accuracy_score(y_true, y_pred) * 100.0),
        "per_class_accuracy": per_class_accuracy,
        "classification_report": report,
        "confusion_matrix": matrix,
    }


def train(dataset_dir: str | Path = DEFAULT_DATASET_DIR, epochs: int = EPOCHS, batch_size: int = BATCH_SIZE) -> dict:
    configure_logging()
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    training_date = datetime.utcnow().isoformat(timespec="seconds") + "Z"
    audit = audit_dataset_integrity(dataset_dir)
    records = discover_records(dataset_dir)
    breed_encoder = LabelEncoder().fit([record.class_name for record in records])
    species_encoder = LabelEncoder().fit([record.animal for record in records])
    classes = breed_encoder.classes_.tolist()
    metadata = write_metadata(records, classes, training_date)
    label_mapping = save_encoder(records, breed_encoder, species_encoder)

    train_records, val_records, test_records = split_records(records, label_attr="class_name")
    tf = import_tensorflow()
    train_ds = make_dataset(tf, train_records, breed_encoder, batch_size, training=True, label_attr="class_name")
    val_ds = make_dataset(tf, val_records, breed_encoder, batch_size, training=False, label_attr="class_name")
    test_ds = make_dataset(tf, test_records, breed_encoder, batch_size, training=False, label_attr="class_name")

    model, backbone = build_model(tf, len(classes), "breed_classifier_efficientnetb3")
    history = model.fit(train_ds, validation_data=val_ds, epochs=epochs, callbacks=callbacks(tf, MODEL_PATH), verbose=1)
    fine_tune_history = fine_tune_model(tf, model, backbone, train_ds, val_ds, MODEL_PATH, epochs)
    model.save(MODEL_PATH)
    model.save(BEST_MODEL_PATH)

    breed_metrics = evaluate_split(model, test_ds, breed_encoder, test_records, "class_name")
    report = {"breed": breed_metrics, "label_mapping": label_mapping, "dataset_audit": audit}
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    CONFUSION_MATRIX_PATH.write_text(json.dumps({"breed": breed_metrics["confusion_matrix"]}, indent=2), encoding="utf-8")

    counts = Counter(record.class_name for record in records)
    summary = {
        "model": str(MODEL_PATH),
        "best_model": str(BEST_MODEL_PATH),
        "label_encoder": str(ENCODER_PATH),
        "label_mapping": str(LABEL_MAPPING_PATH),
        "metadata": str(METADATA_PATH),
        "backbone": "EfficientNetB3",
        "training_date": training_date,
        "mapping": label_mapping,
        "classes": len(classes),
        "breeds": [metadata["by_class"][class_name]["breed"] for class_name in classes],
        "species": sorted(set(item["animal"] for item in metadata["by_class"].values())),
        "total_images": len(records),
        "training_images": len(train_records),
        "validation_images": len(val_records),
        "testing_images": len(test_records),
        "split": {"training": 0.80, "validation": 0.10, "testing": 0.10},
        "dataset_audit": audit,
        "images_per_breed": [
            {
                "class_name": class_name,
                "animal": metadata["by_class"][class_name]["animal"],
                "breed": metadata["by_class"][class_name]["breed"],
                "number_of_images": counts[class_name],
            }
            for class_name in classes
        ],
        "breed_overall_accuracy": breed_metrics["overall_accuracy"],
        "breed_per_class_accuracy": breed_metrics["per_class_accuracy"],
        "training_accuracy": evaluate_accuracy(model, train_ds),
        "validation_accuracy": evaluate_accuracy(model, val_ds),
        "testing_accuracy": breed_metrics["overall_accuracy"],
        "final_metrics": {key: float(value[-1]) for key, value in history.history.items() if value},
        "fine_tune_metrics": {key: float(value[-1]) for key, value in (fine_tune_history.history if fine_tune_history else {}).items() if value},
    }
    HISTORY_PATH.write_text(json.dumps({"training_date": training_date, "history": history.history, "summary": summary}, indent=2), encoding="utf-8")
    LOGGER.info("Training complete. Saved artifacts in %s", MODEL_DIR)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Animal Breed Classifier livestock model.")
    parser.add_argument("--dataset", default=str(DEFAULT_DATASET_DIR), help="Dataset root containing buffalo/ and cow/ folders.")
    parser.add_argument("--epochs", type=int, default=EPOCHS)
    parser.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    args = parser.parse_args()
    print(json.dumps(train(args.dataset, args.epochs, args.batch_size), indent=2))
