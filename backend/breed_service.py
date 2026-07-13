import time
from pathlib import Path

from model_runtime import (
    MODEL_UNAVAILABLE_MESSAGE,
    ModelUnavailable,
    debug_model_payload,
    model_status,
    predict_image,
    validate_artifacts,
)


def predict_breed_details(image_path: str | Path) -> dict:
    started = time.perf_counter()
    try:
        prediction = predict_image(image_path)
    except ModelUnavailable as error:
        status = model_status()
        return {
            **status,
            "success": False,
            "model_loaded": False,
            "error": str(error),
            "animal": "Unknown",
            "species": "Unknown",
            "breed": MODEL_UNAVAILABLE_MESSAGE,
            "canonical_breed": None,
            "confidence": 0.0,
            "origin": "Unknown",
            "native_state": "Unknown",
            "milk_yield": "Unknown",
            "description": "Train the Keras model before running breed prediction.",
            "characteristics": [],
            "facts": [],
            "interesting_facts": [],
            "scientific_name": "Unknown",
            "breed_image": None,
            "fallback_active": False,
            "species_confidence": 0.0,
            "breed_confidence": 0.0,
            "probabilities": {},
            "breed_probabilities": {},
            "top_predictions": [],
            "message": str(error),
            "prediction_time_ms": round((time.perf_counter() - started) * 1000, 2),
        }
    details = prediction.get("metadata") or {}
    facts = details.get("facts") or details.get("interesting_facts") or []

    message = prediction.get("message")
    animal = prediction.get("animal") or prediction.get("species") or details.get("animal") or details.get("species") or "Unknown"
    breed = prediction.get("breed") or prediction.get("canonical_breed") or details.get("breed") or "Unknown"

    return {
        "success": True,
        "model_loaded": True,
        "animal": animal,
        "species": animal,
        "breed": breed,
        "canonical_breed": prediction.get("canonical_breed"),
        "confidence": round(float(prediction.get("confidence") or 0.0), 2),
        "origin": details.get("origin", "Unknown"),
        "native_state": details.get("native_state", details.get("origin", "Unknown")),
        "milk_yield": details.get("milk_yield", "Unknown"),
        "description": details.get("description", "No confident breed metadata is available for this prediction."),
        "characteristics": details.get("characteristics", []),
        "facts": facts,
        "interesting_facts": facts,
        "scientific_name": details.get("scientific_name", "Unknown"),
        "breed_image": details.get("breed_image"),
        "average_weight": details.get("average_weight", "Unknown"),
        "climate": details.get("climate", "Unknown"),
        "purpose": details.get("purpose", "Unknown"),
        "average_male_weight": details.get("average_male_weight", details.get("average_weight", "Unknown")),
        "average_female_weight": details.get("average_female_weight", details.get("average_weight", "Unknown")),
        "height": details.get("height", "Unknown"),
        "government_recognition": details.get("government_recognition", "Unknown"),
        "metadata": details,
        "source": prediction.get("source", "tensorflow_keras_efficientnet"),
        "model_used": prediction.get("model_used", "EfficientNet"),
        "prediction_time_ms": round((time.perf_counter() - started) * 1000, 2),
        "model_status": prediction.get("model_status"),
        "species_model_loaded": prediction.get("species_model_loaded"),
        "breed_model_loaded": prediction.get("breed_model_loaded"),
        "fallback_active": False,
        "species_confidence": prediction.get("species_confidence"),
        "breed_confidence": prediction.get("breed_confidence"),
        "probabilities": prediction.get("probabilities", {}),
        "breed_probabilities": prediction.get("breed_probabilities", {}),
        "top_predictions": prediction.get("top_predictions", []),
        "message": message,
    }


def model_status_details() -> dict:
    return model_status()


def debug_model_details() -> dict:
    return debug_model_payload()


def startup_validation_details() -> dict:
    return validate_artifacts()
