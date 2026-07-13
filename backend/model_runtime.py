import json
import logging
from datetime import datetime
from pathlib import Path

import cv2
import joblib
import numpy as np

LOGGER = logging.getLogger(__name__)

BACKEND_DIR = Path(__file__).resolve().parent
ROOT_DIR = BACKEND_DIR.parent
MODEL_DIR = BACKEND_DIR / "models"
ENCODER_PATH = MODEL_DIR / "label_encoder.pkl"
METADATA_PATH = MODEL_DIR / "breed_metadata.json"
SPECIES_MODEL_PATH = MODEL_DIR / "species_classifier.keras"
LABEL_MAPPING_PATH = MODEL_DIR / "label_mapping.json"

SEARCH_DIRS = (
    BACKEND_DIR / "models",
    BACKEND_DIR / "ml" / "models",
    ROOT_DIR / "ml" / "models",
    ROOT_DIR / "models",
)
MODEL_EXTENSIONS = {".keras", ".h5", ".joblib", ".pkl"}
MODEL_UNAVAILABLE_MESSAGE = "Model not trained yet."
LOW_CONFIDENCE_MESSAGE = "Prediction unavailable"
LOW_CONFIDENCE_HELP = "Confidence is informational only; the highest-probability class is returned."
DEFAULT_CONFIDENCE_THRESHOLD = 0.0

BREED_MODEL = None
SPECIES_MODEL = None
BREED_ENCODER = None
SPECIES_ENCODER = None
ENCODERS = None
METADATA = None
LABEL_MAPPING = None
TF = None
BREED_PREDICT_FN = None
SPECIES_PREDICT_FN = None
LOADED_MODEL_PATH = None
LOADED_MODEL_TYPE = None
LOAD_ERROR = None


class ModelUnavailable(RuntimeError):
    pass


def ensure_runtime_dirs() -> None:
    for path in (BACKEND_DIR / "models", BACKEND_DIR / "uploads", BACKEND_DIR / "logs", BACKEND_DIR / "cache"):
        path.mkdir(parents=True, exist_ok=True)


def configure_model_logging() -> None:
    ensure_runtime_dirs()
    log_path = BACKEND_DIR / "logs" / "model.log"
    if not any(isinstance(handler, logging.FileHandler) and Path(handler.baseFilename) == log_path for handler in LOGGER.handlers):
        handler = logging.FileHandler(log_path, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        LOGGER.addHandler(handler)
    LOGGER.setLevel(logging.INFO)


configure_model_logging()


def reset_loaded_artifacts() -> None:
    global BREED_MODEL, SPECIES_MODEL, BREED_ENCODER, SPECIES_ENCODER, ENCODERS, METADATA, LABEL_MAPPING, TF, BREED_PREDICT_FN, SPECIES_PREDICT_FN
    global LOADED_MODEL_PATH, LOADED_MODEL_TYPE, LOAD_ERROR
    BREED_MODEL = None
    SPECIES_MODEL = None
    BREED_ENCODER = None
    SPECIES_ENCODER = None
    ENCODERS = None
    METADATA = None
    LABEL_MAPPING = None
    TF = None
    BREED_PREDICT_FN = None
    SPECIES_PREDICT_FN = None
    LOADED_MODEL_PATH = None
    LOADED_MODEL_TYPE = None
    LOAD_ERROR = None


def model_candidates() -> list[Path]:
    candidates = []
    for directory in SEARCH_DIRS:
        if not directory.exists():
            continue
        for path in directory.rglob("*"):
            if path.is_file() and path.suffix.lower() in MODEL_EXTENSIONS and path.name.lower() not in {"label_encoder.pkl", "encoder.pkl", "species_classifier.keras"}:
                candidates.append(path)
            elif path.is_dir() and (path / "saved_model.pb").exists():
                candidates.append(path)
    return sorted(candidates, key=lambda item: item.stat().st_mtime, reverse=True)


def find_newest_model() -> Path | None:
    for candidate in model_candidates():
        if candidate.is_dir() or candidate.stat().st_size > 0:
            return candidate
    return None


def find_companion_file(model_path: Path | None, names: tuple[str, ...], fallback: Path | None = None) -> Path | None:
    roots = []
    if model_path:
        roots.append(model_path if model_path.is_dir() else model_path.parent)
    roots.extend(SEARCH_DIRS)
    for root in roots:
        if not root.exists():
            continue
        for name in names:
            direct = root / name
            if direct.exists():
                return direct
        for path in root.rglob("*"):
            if path.name in names:
                return path
    if fallback and fallback.exists():
        return fallback
    return None


def missing_artifacts() -> list[str]:
    model_path = find_newest_model()
    missing = []
    if model_path is None:
        missing.append("trained model in backend/models/, backend/ml/models/, ml/models/, or models/")
    if find_companion_file(model_path, ("label_encoder.pkl", "breed_label_encoder.pkl", "encoder.pkl"), ENCODER_PATH) is None:
        missing.append("label_encoder.pkl")
    if find_companion_file(model_path, ("breed_metadata.json", "metadata.json"), METADATA_PATH) is None:
        missing.append("breed_metadata.json")
    return missing


def validate_artifacts() -> dict:
    missing = missing_artifacts()
    return {"ok": not missing, "missing_files": missing}


def get_label_encoder(encoders: dict):
    encoder = encoders.get("label_encoder") or encoders.get("breed_encoder")
    if encoder is None:
        raise ModelUnavailable("label_encoder.pkl is missing label_encoder/breed_encoder.")
    return encoder


def normalize_class_key(class_label: str) -> str:
    label = str(class_label).replace("\\", "/")
    return label.split("/", 1)[-1] if "/" in label else label


def metadata_for_class(metadata: dict, class_label: str) -> dict:
    by_class = metadata.get("by_class", {}) if isinstance(metadata, dict) else {}
    by_breed = metadata.get("by_breed", {}) if isinstance(metadata, dict) else {}
    class_key = normalize_class_key(class_label)
    breed_key = " ".join(part.capitalize() for part in class_key.replace("_", " ").replace("-", " ").split())
    direct = by_class.get(class_label) or by_class.get(class_key) or by_breed.get(breed_key) or metadata.get(class_key, {})
    if direct:
        return direct
    for key, value in by_class.items():
        if normalize_class_key(key) == class_key:
            return value
        if isinstance(value, dict) and normalize_class_key(str(value.get("breed", ""))) == class_key:
            return value
    for key, value in by_breed.items():
        if normalize_class_key(key) == class_key:
            return value
    return {}


def class_display(encoders: dict, metadata: dict, class_label: str) -> tuple[str, str]:
    class_key = normalize_class_key(class_label)
    details = metadata_for_class(metadata, class_label)
    class_to_animal = encoders.get("class_to_animal", {})
    class_to_breed = encoders.get("class_to_breed", {})
    animal = details.get("animal") or details.get("species") or class_to_animal.get(class_label) or class_to_animal.get(class_key)
    breed = details.get("breed") or class_to_breed.get(class_label) or class_to_breed.get(class_key)
    if not breed:
        breed = " ".join(part.capitalize() for part in class_key.replace("_", " ").replace("-", " ").split())
    return animal or "Unknown", breed


def metadata_fields(details: dict) -> dict:
    return {
        "scientific_name": details.get("scientific_name"),
        "origin": details.get("origin"),
        "native_state": details.get("native_state") or details.get("origin"),
        "milk_yield": details.get("milk_yield"),
        "average_male_weight": details.get("average_male_weight") or details.get("average_weight"),
        "average_female_weight": details.get("average_female_weight") or details.get("average_weight"),
        "height": details.get("height"),
        "climate": details.get("climate"),
        "purpose": details.get("purpose"),
        "characteristics": details.get("characteristics", []),
        "interesting_facts": details.get("interesting_facts") or details.get("facts", []),
        "government_recognition": details.get("government_recognition"),
    }


def status_breeds(encoders: dict, metadata: dict, encoder) -> list[str]:
    return [class_display(encoders, metadata, str(class_name))[1] for class_name in encoder.classes_.tolist()]


def status_species(encoders: dict, metadata: dict, encoder) -> list[str]:
    return sorted({class_display(encoders, metadata, str(class_name))[0] for class_name in encoder.classes_.tolist()})


def training_date() -> str | None:
    history_path = find_companion_file(LOADED_MODEL_PATH, ("training_history.json",), MODEL_DIR / "training_history.json")
    if history_path:
        try:
            payload = json.loads(history_path.read_text(encoding="utf-8"))
            found = payload.get("training_date") or payload.get("summary", {}).get("training_date")
            if found:
                return found
        except Exception:
            LOGGER.warning("Could not parse training_history.json", exc_info=True)
    if LOADED_MODEL_PATH:
        return datetime.fromtimestamp(LOADED_MODEL_PATH.stat().st_mtime).isoformat(timespec="seconds")
    return None


def load_artifacts():
    global BREED_MODEL, SPECIES_MODEL, BREED_ENCODER, SPECIES_ENCODER, ENCODERS, METADATA, LABEL_MAPPING, TF, BREED_PREDICT_FN, SPECIES_PREDICT_FN
    global LOADED_MODEL_PATH, LOADED_MODEL_TYPE, LOAD_ERROR
    if BREED_MODEL is not None and BREED_ENCODER is not None and METADATA is not None:
        return BREED_MODEL, SPECIES_MODEL, ENCODERS, METADATA, LABEL_MAPPING

    model_path = find_newest_model()
    encoder_path = find_companion_file(model_path, ("label_encoder.pkl", "breed_label_encoder.pkl", "encoder.pkl"), ENCODER_PATH)
    metadata_path = find_companion_file(model_path, ("breed_metadata.json", "metadata.json"), METADATA_PATH)
    mapping_path = find_companion_file(model_path, ("label_mapping.json",), LABEL_MAPPING_PATH)
    missing = []
    if model_path is None:
        missing.append("trained model")
    if encoder_path is None:
        missing.append("label_encoder.pkl")
    if metadata_path is None:
        missing.append("breed_metadata.json")
    if missing:
        raise ModelUnavailable(f"{MODEL_UNAVAILABLE_MESSAGE} Missing: {', '.join(missing)}")

    try:
        tf = None
        model_type = "SavedModel" if model_path.is_dir() else model_path.suffix.lower().lstrip(".")
        if model_type in {"keras", "h5", "SavedModel"}:
            import tensorflow as tf
        TF = tf
        LOADED_MODEL_PATH = model_path
        LOADED_MODEL_TYPE = model_type
        BREED_MODEL = joblib.load(model_path) if model_type in {"joblib", "pkl"} else tf.keras.models.load_model(model_path)
        if SPECIES_MODEL_PATH.exists() and tf is not None:
            SPECIES_MODEL = tf.keras.models.load_model(SPECIES_MODEL_PATH)
        ENCODERS = joblib.load(encoder_path)
        BREED_ENCODER = get_label_encoder(ENCODERS)
        SPECIES_ENCODER = ENCODERS.get("species_encoder")
        METADATA = json.loads(metadata_path.read_text(encoding="utf-8"))
        LABEL_MAPPING = json.loads(mapping_path.read_text(encoding="utf-8")) if mapping_path else ENCODERS.get("label_mapping")
        if not LABEL_MAPPING:
            LABEL_MAPPING = {
                "breed": {str(index): str(label) for index, label in enumerate(BREED_ENCODER.classes_)},
                "species": {str(index): str(label) for index, label in enumerate(SPECIES_ENCODER.classes_)} if SPECIES_ENCODER is not None else {},
                "class_to_animal": ENCODERS.get("class_to_animal", {}),
                "class_to_breed": ENCODERS.get("class_to_breed", {}),
            }
        if tf is not None and model_type in {"keras", "h5", "SavedModel"}:
            @tf.function(reduce_retracing=True)
            def compiled_breed_predict(batch):
                return BREED_MODEL(batch, training=False)

            BREED_PREDICT_FN = compiled_breed_predict
            if SPECIES_MODEL is not None:
                @tf.function(reduce_retracing=True)
                def compiled_species_predict(batch):
                    return SPECIES_MODEL(batch, training=False)

                SPECIES_PREDICT_FN = compiled_species_predict
            image_size = tuple(ENCODERS.get("image_size", (300, 300)))
            warmup = tf.zeros((1, image_size[0], image_size[1], 3), dtype=tf.float32)
            _ = BREED_PREDICT_FN(warmup)
            if SPECIES_PREDICT_FN is not None:
                _ = SPECIES_PREDICT_FN(warmup)
        LOAD_ERROR = None
    except Exception as error:
        LOAD_ERROR = str(error)
        LOGGER.exception("Model loading failed: %s", error)
        raise

    species = status_species(ENCODERS, METADATA, BREED_ENCODER)
    breeds = status_breeds(ENCODERS, METADATA, BREED_ENCODER)
    LOGGER.info("Model Loaded Successfully path=%s type=%s classes=%s", LOADED_MODEL_PATH, LOADED_MODEL_TYPE, len(BREED_ENCODER.classes_))
    print("[OK] Model Loaded Successfully")
    print(f"Model Name: {LOADED_MODEL_PATH.name}")
    print(f"Number of Classes: {len(BREED_ENCODER.classes_)}")
    print(f"Species: {species}")
    print(f"Breeds: {breeds}")
    print(f"Model Version: {LOADED_MODEL_TYPE}")
    print(f"Training Date: {training_date()}")
    return BREED_MODEL, SPECIES_MODEL, ENCODERS, METADATA, LABEL_MAPPING


def model_status() -> dict:
    validation = validate_artifacts()
    if not validation["ok"]:
        error = f"{MODEL_UNAVAILABLE_MESSAGE} Missing: {', '.join(validation['missing_files'])}"
        LOGGER.error(error)
        return {
            "backend": "running",
            "success": False,
            "model_status": MODEL_UNAVAILABLE_MESSAGE,
            "model_loaded": False,
            "metadata_loaded": False,
            "missing_files": validation["missing_files"],
            "model_path": None,
            "model_type": None,
            "classes": [],
            "class_names": [],
            "breeds": [],
            "species": [],
            "training_date": None,
            "error": error,
        }
    try:
        _, _, encoders, metadata, label_mapping = load_artifacts()
        encoder = get_label_encoder(encoders)
        class_names = [str(item) for item in encoder.classes_.tolist()]
        return {
            "backend": "running",
            "success": True,
            "model_status": "Model Ready",
            "model_loaded": True,
            "metadata_loaded": bool(metadata),
            "fallback_active": False,
            "missing_files": [],
            "model_path": str(LOADED_MODEL_PATH),
            "model_type": LOADED_MODEL_TYPE,
            "model_name": LOADED_MODEL_PATH.name if LOADED_MODEL_PATH else None,
            "model_version": LOADED_MODEL_TYPE,
            "classes": class_names,
            "class_count": len(class_names),
            "breed_classes": class_names,
            "breeds": status_breeds(encoders, metadata, encoder),
            "species": status_species(encoders, metadata, encoder),
            "species_classes": status_species(encoders, metadata, encoder),
            "loaded_label_mapping": label_mapping,
            "training_date": training_date(),
            "metadata_entries": len(metadata.get("by_class", {})),
            "pipeline": "auto-discovered EfficientNet classifier",
            "animal_mapping": label_mapping.get("class_to_animal", {}) if isinstance(label_mapping, dict) else {},
            "model_summary": model_summary_text(),
        }
    except Exception as error:
        LOGGER.exception("Model status failed: %s", error)
        return {
            "backend": "running",
            "success": False,
            "model_status": MODEL_UNAVAILABLE_MESSAGE,
            "model_loaded": False,
            "metadata_loaded": False,
            "missing_files": [],
            "model_path": str(find_newest_model()) if find_newest_model() else None,
            "model_type": None,
            "classes": [],
            "class_names": [],
            "breeds": [],
            "species": [],
            "training_date": None,
            "error": str(error),
            "message": str(error),
        }


def debug_model_payload() -> dict:
    status = model_status()
    return {
        **status,
        "loaded_model": status.get("model_loaded", False),
        "number_of_breeds": status.get("class_count", 0),
        "metadata_entries": status.get("metadata_entries", 0),
        "encoder_classes": status.get("classes", []),
        "animal_mapping": status.get("animal_mapping", {}),
        "top_prediction": None,
        "model_summary": status.get("model_summary"),
    }


def model_summary_text() -> str | None:
    if BREED_MODEL is None:
        return None
    if hasattr(BREED_MODEL, "summary"):
        lines = []
        BREED_MODEL.summary(print_fn=lines.append)
        return "\n".join(lines)
    return type(BREED_MODEL).__name__


def predict_scores(batch: np.ndarray) -> np.ndarray:
    if BREED_PREDICT_FN is not None:
        tensor = TF.convert_to_tensor(batch, dtype=TF.float32)
        outputs = BREED_PREDICT_FN(tensor)
        if isinstance(outputs, dict):
            outputs = outputs["breed"] if "breed" in outputs else next(iter(outputs.values()))
        return outputs.numpy()[0]
    if hasattr(BREED_MODEL, "predict_proba"):
        return BREED_MODEL.predict_proba(batch.reshape((batch.shape[0], -1)))[0]
    raise ModelUnavailable("Loaded model does not expose a supported prediction API.")


def preprocess_for_model(image_path: str | Path, image_size: tuple[int, int]) -> np.ndarray:
    image = cv2.imread(str(image_path))
    if image is None or image.size == 0:
        raise ValueError(f"Unsupported image: {image_path}")
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image = cv2.resize(image, image_size, interpolation=cv2.INTER_AREA)
    return image.astype(np.float32)


def predict_image(image_path: str | Path, threshold: float | None = None) -> dict:
    _, _, encoders, metadata, label_mapping = load_artifacts()
    encoder = get_label_encoder(encoders)
    image_size = tuple(encoders.get("image_size", (300, 300)))
    batch = np.expand_dims(preprocess_for_model(image_path, image_size), axis=0).astype(np.float32)
    scores = predict_scores(batch)
    top_indices = np.argsort(scores)[::-1][:3]
    top_predictions = []
    animal_probabilities = {}

    for index in top_indices:
        class_label = str(encoder.inverse_transform([int(index)])[0])
        animal, breed = class_display(encoders, metadata, class_label)
        confidence = round(float(scores[index]) * 100.0, 2)
        top_predictions.append({"class_index": int(index), "animal": animal, "species": animal, "breed": breed, "class_name": normalize_class_key(class_label), "confidence": confidence})

    for index, score in enumerate(scores):
        class_label = str(encoder.inverse_transform([int(index)])[0])
        animal, _ = class_display(encoders, metadata, class_label)
        animal_probabilities[animal] = animal_probabilities.get(animal, 0.0) + float(score) * 100.0

    best = top_predictions[0]
    details = metadata_for_class(metadata, best["class_name"])
    confidence = best["confidence"]
    LOGGER.info("Prediction path=%s class_index=%s class_name=%s confidence=%.2f mapping=%s", image_path, best["class_index"], best["breed"], confidence, label_mapping)
    print(f"Loaded label mapping: {label_mapping}")
    print(f"Predicted class index: {best['class_index']}")
    print(f"Predicted class name: {best['breed']}")
    print(f"Confidence score: {confidence}")

    return {
        **model_status(),
        "success": True,
        "model_loaded": True,
        "animal": best["animal"],
        "species": best["animal"],
        "breed": best["breed"],
        "canonical_breed": best["breed"],
        "confidence": confidence,
        "species_confidence": round(animal_probabilities.get(best["animal"], confidence), 2),
        "breed_confidence": confidence,
        "probabilities": {animal: round(score, 2) for animal, score in animal_probabilities.items()},
        "breed_probabilities": {item["breed"]: item["confidence"] for item in top_predictions},
        "top_predictions": top_predictions,
        "message": None,
        "metadata": {**details, **metadata_fields(details)} if details else {},
        "source": "tensorflow_keras_efficientnet" if LOADED_MODEL_TYPE in {"keras", "h5", "SavedModel"} else "sklearn_joblib",
        "model_used": encoders.get("backbone", "EfficientNetB3"),
    }
