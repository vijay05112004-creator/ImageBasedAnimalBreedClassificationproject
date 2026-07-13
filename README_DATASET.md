# Dataset Guide

This project detects classes dynamically from the dataset folders. Add a new cow or buffalo breed by creating a new folder. No source code change is required.

## Folder Structure

```text
dataset/
  buffalo/
    murrah/
      image_001.jpg
      image_002.jpg
    surti/
      image_001.jpg
  cow/
    gir/
      image_001.jpg
    kangayam/
      image_001.jpg
```

Every direct folder inside `dataset/buffalo/` and `dataset/cow/` becomes one trainable class.

## Supported Image Formats

Supported extensions:

```text
.jpg, .jpeg, .png, .webp, .bmp
```

The loader ignores hidden files, `.gitkeep`, `desktop.ini`, `Thumbs.db`, corrupt images, unsupported files, and duplicate image files.

## Minimum Images

Minimum recommended per breed:

```text
20 images
```

Training continues if a class has fewer than 20 images, but it prints a warning.

## Recommended Images

Use clear side-view animal photos with the full body visible. Include different lighting, age, background, pose, distance, and farm conditions. For high accuracy, use 150-300 good images per breed, balanced across all breeds.

Avoid screenshots with text, unrelated animals, logos, watermarks, extreme blur, duplicate frames, and images where the animal is heavily blocked.

## Training

From the project root:

```bash
python train.py --dataset dataset --epochs 25 --batch-size 16
```

Training saves:

```text
backend/models/breed_classifier.keras
backend/models/label_encoder.pkl
backend/models/breed_metadata.json
backend/models/training_history.json
```

If `backend/models/breed_classifier.keras` already exists and the class count is compatible, training resumes from the saved weights.

## Prediction

From the project root:

```bash
python predict.py path/to/image.jpg
```

The Flask API also keeps the existing endpoints:

```text
POST /predict
POST /predict-breed
GET  /model-status
```

Predictions return animal, breed, confidence, and top-5 breed predictions. If confidence is below 70%, the API returns `Unknown Breed` with a request for a clearer side-view image.
