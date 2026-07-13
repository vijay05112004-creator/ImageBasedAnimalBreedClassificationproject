import json
import os
from functools import lru_cache

import joblib

IMAGE_SIZE = (224, 224)
MODEL_PATH = os.getenv("MODEL_PATH", os.path.join(os.path.dirname(__file__), "artifacts", "breed_classifier.joblib"))
CLASS_PATH = os.getenv("CLASS_PATH", os.path.join(os.path.dirname(__file__), "artifacts", "species_classes.json"))


@lru_cache(maxsize=1)
def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError("No trained model found.")
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def load_classes():
    with open(CLASS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)
