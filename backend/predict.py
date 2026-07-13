import json
import logging
from pathlib import Path

import joblib
import cv2
import numpy as np

LOGGER = logging.getLogger(__name__)

BACKEND_DIR = Path(__file__).resolve().parent
MODEL_DIR = BACKEND_DIR / "models"
MODEL_PATH = MODEL_DIR / "breed_classifier.keras"
SPECIES_MODEL_PATH = MODEL_DIR / "species_classifier.keras"
ENCODER_PATH = MODEL_DIR / "label_encoder.pkl"
METADATA_PATH = MODEL_DIR / "breed_metadata.json"
LABEL_MAPPING_PATH = MODEL_DIR / "label_mapping.json"
REQUIRED_ARTIFACTS = (MODEL_PATH, SPECIES_MODEL_PATH, ENCODER_PATH, METADATA_PATH, LABEL_MAPPING_PATH)
LOW_CONFIDENCE_MESSAGE = "Unknown Species"
LOW_BREED_CONFIDENCE_MESSAGE = "Unknown Breed"
LOW_CONFIDENCE_HELP = "Prediction confidence is below 70%. Upload a clearer side-view livestock image."
MODEL_UNAVAILABLE_MESSAGE = "Model not trained yet."
DEFAULT_CONFIDENCE_THRESHOLD = 70.0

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


class ModelUnavailable(RuntimeError):
    pass


def missing_artifacts() -> list[str]:
    return [str(path) for path in REQUIRED_ARTIFACTS if not path.exists()]


def validate_artifacts() -> dict:
    missing = missing_artifacts()
    return {"ok": not missing, "missing_files": missing}


def get_label_encoder(encoders: dict):
    encoder = encoders.get("label_encoder") or encoders.get("breed_encoder")
    if encoder is None:
        raise ModelUnavailable("label_encoder.pkl is missing label_encoder/breed_encoder.")
    return encoder


def get_species_encoder(encoders: dict):
    encoder = encoders.get("species_encoder")
    if encoder is None:
        raise ModelUnavailable("label_encoder.pkl is missing species_encoder.")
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
    if not animal and details:
        animal = details.get("species") or details.get("animal")
    return animal or "Unknown", breed


def load_artifacts():
    global BREED_MODEL, SPECIES_MODEL, BREED_ENCODER, SPECIES_ENCODER, ENCODERS, METADATA, LABEL_MAPPING, TF, BREED_PREDICT_FN, SPECIES_PREDICT_FN

    if BREED_MODEL is not None and SPECIES_MODEL is not None and BREED_ENCODER is not None and SPECIES_ENCODER is not None and METADATA is not None:
        return BREED_MODEL, SPECIES_MODEL, ENCODERS, METADATA, LABEL_MAPPING

    missing = missing_artifacts()
    if missing:
        raise ModelUnavailable(f"{MODEL_UNAVAILABLE_MESSAGE}. Missing files: {', '.join(missing)}")

    try:
        import tensorflow as tf
    except Exception as error:
        raise ModelUnavailable("TensorFlow is required to load breed_classifier.keras.") from error

    TF = tf
    BREED_MODEL = tf.keras.models.load_model(MODEL_PATH)
    SPECIES_MODEL = tf.keras.models.load_model(SPECIES_MODEL_PATH)
    ENCODERS = joblib.load(ENCODER_PATH)
    BREED_ENCODER = get_label_encoder(ENCODERS)
    SPECIES_ENCODER = get_species_encoder(ENCODERS)
    METADATA = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    LABEL_MAPPING = json.loads(LABEL_MAPPING_PATH.read_text(encoding="utf-8"))
    if ENCODERS.get("label_mapping") != LABEL_MAPPING:
        LOGGER.warning("label_encoder.pkl mapping differs from label_mapping.json; using label_mapping.json for reporting.")

    @tf.function(reduce_retracing=True)
    def compiled_breed_predict(batch):
        return BREED_MODEL(batch, training=False)

    @tf.function(reduce_retracing=True)
    def compiled_species_predict(batch):
        return SPECIES_MODEL(batch, training=False)

    BREED_PREDICT_FN = compiled_breed_predict
    SPECIES_PREDICT_FN = compiled_species_predict
    image_size = tuple(ENCODERS.get("image_size", (300, 300)))
    warmup = tf.zeros((1, image_size[0], image_size[1], 3), dtype=tf.float32)
    _ = BREED_PREDICT_FN(warmup)
    _ = SPECIES_PREDICT_FN(warmup)
    LOGGER.info("Loaded species classifier from %s with mapping %s", SPECIES_MODEL_PATH, LABEL_MAPPING.get("species"))
    LOGGER.info("Loaded breed classifier from %s with mapping %s", MODEL_PATH, LABEL_MAPPING.get("breed"))
    print(f"Loaded label mapping: {json.dumps(LABEL_MAPPING, indent=2)}")
    return BREED_MODEL, SPECIES_MODEL, ENCODERS, METADATA, LABEL_MAPPING


def model_status() -> dict:
    validation = validate_artifacts()
    if not validation["ok"]:
        return {
            "model_status": MODEL_UNAVAILABLE_MESSAGE,
            "model_loaded": False,
            "species_model_loaded": False,
            "breed_model_loaded": False,
            "fallback_active": False,
            "missing_files": validation["missing_files"],
            "model_path": str(MODEL_PATH),
            "pipeline": "EfficientNetB3 singleton breed classifier",
        }

    try:
        _, _, encoders, metadata, label_mapping = load_artifacts()
        encoder = get_label_encoder(encoders)
        classes = [str(item) for item in encoder.classes_.tolist()]
        breeds = [class_display(encoders, metadata, class_name)[1] for class_name in classes]
        species = sorted({class_display(encoders, metadata, class_name)[0] for class_name in classes})
        return {
            "model_status": "Real Model Loaded",
            "model_loaded": True,
            "species_model_loaded": True,
            "breed_model_loaded": True,
            "fallback_active": False,
            "missing_files": [],
            "model_path": str(MODEL_PATH),
            "species_model_path": str(SPECIES_MODEL_PATH),
            "classes": len(classes),
            "breed_classes": classes,
            "breeds": breeds,
            "species": species,
            "species_classes": species,
            "loaded_label_mapping": label_mapping,
            "metadata_entries": len(metadata.get("by_class", {})),
            "pipeline": "EfficientNetB3 species gate + EfficientNetB3 breed classifier",
        }
    except Exception as error:
        return {
            "model_status": MODEL_UNAVAILABLE_MESSAGE,
            "model_loaded": False,
            "species_model_loaded": False,
            "breed_model_loaded": False,
            "fallback_active": False,
            "missing_files": [],
            "model_path": str(MODEL_PATH),
            "message": str(error),
            "pipeline": "EfficientNetB3 species gate + EfficientNetB3 breed classifier",
        }


def debug_model_payload() -> dict:
    status = model_status()
    return {
        "classes": status.get("classes", 0),
        "breeds": status.get("breeds", []),
        "species": status.get("species", []),
        "model_loaded": status.get("model_loaded", False),
        "metadata_entries": status.get("metadata_entries", 0),
        "missing_files": status.get("missing_files", []),
    }


def predict_scores(batch: np.ndarray, compiled_predict) -> np.ndarray:
    if TF is None or compiled_predict is None:
        raise ModelUnavailable("Prediction function is not initialized.")
    tensor = TF.convert_to_tensor(batch, dtype=TF.float32)
    outputs = compiled_predict(tensor)
    if isinstance(outputs, dict):
        outputs = outputs["breed"] if "breed" in outputs else next(iter(outputs.values()))
    return outputs.numpy()[0]


def preprocess_for_model(image_path: str | Path, image_size: tuple[int, int]) -> np.ndarray:
    image = cv2.imread(str(image_path))
    if image is None or image.size == 0:
        raise ValueError(f"Unsupported image: {image_path}")
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image = cv2.resize(image, image_size, interpolation=cv2.INTER_AREA)
    return image.astype(np.float32)


def predict_image(image_path: str | Path, threshold: float | None = None) -> dict:
    _, _, encoders, metadata, label_mapping = load_artifacts()
    breed_encoder = get_label_encoder(encoders)
    species_encoder = get_species_encoder(encoders)
    image_size = tuple(encoders.get("image_size", (300, 300)))
    confidence_threshold = float(threshold if threshold is not None else encoders.get("confidence_threshold", DEFAULT_CONFIDENCE_THRESHOLD))

    image = preprocess_for_model(image_path, image_size)
    batch = np.expand_dims(image, axis=0).astype(np.float32)
    species_scores = predict_scores(batch, SPECIES_PREDICT_FN)
    breed_scores = predict_scores(batch, BREED_PREDICT_FN)

    species_top_indices = np.argsort(species_scores)[::-1][:3]
    species_top_predictions = []
    for index in species_top_indices:
        class_name = str(species_encoder.inverse_transform([int(index)])[0])
        confidence = round(float(species_scores[index]) * 100.0, 2)
        species_top_predictions.append({"class_index": int(index), "species": class_name, "confidence": confidence})

    species_index = int(species_top_indices[0])
    species_name = species_top_predictions[0]["species"]
    species_confidence = species_top_predictions[0]["confidence"]
    LOGGER.info("Loaded label mapping: %s", label_mapping)
    LOGGER.info("Predicted species class index=%s name=%s confidence=%.2f", species_index, species_name, species_confidence)
    print(f"Loaded label mapping: {label_mapping}")
    print(f"Predicted class index: {species_index}")
    print(f"Predicted class name: {species_name}")
    print(f"Confidence score: {species_confidence}")

    top_indices = np.argsort(breed_scores)[::-1][:3]
    top_predictions = []
    animal_probabilities = {}

    for index in top_indices:
        class_label = str(breed_encoder.inverse_transform([int(index)])[0])
        animal, breed = class_display(encoders, metadata, class_label)
        confidence = round(float(breed_scores[index]) * 100.0, 2)
        top_predictions.append(
            {"class_index": int(index), "animal": animal, "species": animal, "breed": breed, "class_name": normalize_class_key(class_label), "confidence": confidence}
        )

    for index, score in enumerate(breed_scores):
        class_label = str(breed_encoder.inverse_transform([int(index)])[0])
        animal, _ = class_display(encoders, metadata, class_label)
        animal_probabilities[animal] = animal_probabilities.get(animal, 0.0) + float(score) * 100.0

    best = top_predictions[0]
    breed_confidence = best["confidence"]
    low_species_confidence = species_confidence < confidence_threshold
    low_breed_confidence = breed_confidence < confidence_threshold
    details = metadata_for_class(metadata, best["class_name"])
    LOGGER.info("Predicted breed class index=%s name=%s confidence=%.2f", best["class_index"], best["breed"], breed_confidence)

    if low_species_confidence:
        return {
            **model_status(),
            "animal": LOW_CONFIDENCE_MESSAGE,
            "species": LOW_CONFIDENCE_MESSAGE,
            "breed": LOW_CONFIDENCE_MESSAGE,
            "canonical_breed": None,
            "confidence": species_confidence,
            "species_confidence": species_confidence,
            "breed_confidence": breed_confidence,
            "probabilities": {item["species"]: item["confidence"] for item in species_top_predictions},
            "breed_probabilities": {item["breed"]: item["confidence"] for item in top_predictions},
            "top_predictions": species_top_predictions,
            "breed_top_predictions": top_predictions,
            "message": LOW_CONFIDENCE_HELP,
            "metadata": {},
            "source": "tensorflow_keras_efficientnet",
            "model_used": encoders.get("backbone", "EfficientNetB3"),
        }

    return {
        **model_status(),
        "animal": species_name,
        "species": species_name,
        "breed": LOW_BREED_CONFIDENCE_MESSAGE if low_breed_confidence else best["breed"],
        "canonical_breed": best["breed"],
        "confidence": min(species_confidence, breed_confidence),
        "species_confidence": species_confidence,
        "breed_confidence": breed_confidence,
        "probabilities": {animal: round(score, 2) for animal, score in animal_probabilities.items()},
        "breed_probabilities": {item["breed"]: item["confidence"] for item in top_predictions},
        "top_predictions": top_predictions,
        "species_top_predictions": species_top_predictions,
        "message": LOW_CONFIDENCE_HELP if low_breed_confidence else None,
        "metadata": details,
        "source": "tensorflow_keras_efficientnet",
        "model_used": encoders.get("backbone", "EfficientNetB3"),
    }
