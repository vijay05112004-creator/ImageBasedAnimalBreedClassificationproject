# Training Guide

Run from the project root:

```powershell
.\.venv\Scripts\Activate.ps1
python train.py
```

The pipeline scans images, removes background, crops the animal, resizes to 300x300, augments data, splits train/validation/test, trains a multi-head species and breed classifier, evaluates it, and exports metadata, label encoders, TensorBoard logs, and a classification report.

TensorFlow/Keras EfficientNetV2B0 is used for transfer learning, with EfficientNetB3 as the architecture fallback if EfficientNetV2B0 is unavailable. The trainer does not use dummy predictions, fake confidence, or non-deep-learning fallback classifiers.

Artifacts are written to:

```text
backend/models/
  breed_classifier.keras
  label_encoder.pkl
  breed_metadata.json
```
