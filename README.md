# Animal Breed Classifier

Production-ready livestock breed identification and management platform for image-based cow/buffalo classification, animal registration, vaccination tracking, breeding records, health monitoring, subsidy guidance, GIS mapping, QR codes, reminders, and digital passport export.

The prediction pipeline is strict: it uses a trained TensorFlow/Keras model only. It never returns dummy predictions, fake confidence, or a fallback breed. If confidence is below 70%, the API returns `Unknown Breed`.

## Tech Stack

- Frontend: React 18, Vite, Tailwind CSS, React Router, Axios
- Backend: Flask, Flask-CORS, Flask-JWT-Extended, SQLAlchemy
- ML: TensorFlow/Keras EfficientNetV2B0 transfer learning, with EfficientNetB3 as the architecture fallback
- Preprocessing: OpenCV background removal, animal crop, enhancement, resize, and Keras augmentation

## Project Structure

```text
frontend/  React dashboard application
backend/   Flask API, models, auth, QR/PDF/reminder services
backend/
  models/
    breed_classifier.keras
    label_encoder.pkl
    breed_metadata.json
  train.py
  predict.py
  preprocess.py
  dataset_loader.py
docs/       API, dataset, and training guides
```

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd frontend
npm install
```

## Dataset

Place real images in:

```text
dataset/
  buffalo/
    Murrah/
    Jaffarabadi/
    Surti/
    Mehsana/
    Bhadawari/
    Nagpuri/
    Pandharpuri/
    NiliRavi/
    Toda/
    Banni/
  cow/
    Gir/
    Sahiwal/
    Ongole/
    Hariana/
    Kankrej/
    Tharparkar/
    Deoni/
    Hallikar/
    RedSindhi/
    Rathi/
```

Use real field images, not placeholders. A useful starting point is at least 30-50 images per breed with varied angles, lighting, backgrounds, and animals. If no valid images exist, training stops with a clear error and does not create a fake model.

## Training

```powershell
.\.venv\Scripts\Activate.ps1
python train.py
```

Optional:

```powershell
python train.py --epochs 25
python train.py --batch-size 8
python train.py --dataset dataset
```

Artifacts are saved automatically to:

```text
backend/models/
  breed_classifier.keras
  label_encoder.pkl
  breed_metadata.json
```

Training uses automatic image loading, train/validation/test split, OpenCV preprocessing, Keras augmentation, EfficientNetV2 transfer learning, mixed precision, GPU memory growth, `EarlyStopping`, `ReduceLROnPlateau`, `ModelCheckpoint`, and `TensorBoard` logs under `backend/logs/fit/`.

## Start Backend

```powershell
.\.venv\Scripts\Activate.ps1
cd backend
python app.py
```

API base URL: `http://127.0.0.1:5000/api`

## Start Frontend

```powershell
cd frontend
npm run dev
```

Frontend URL: `http://127.0.0.1:5173`

## Core Modules

- Authentication with admin, FLW, and owner roles
- Animal registration with image upload and AI confidence visualization
- Species-first breed classifier for supported Indian cow and buffalo breeds
- Vaccination records with reminders
- Breeding history, pregnancy status, and delivery reminders
- Health issue reporting and disease monitoring records
- Owner Aadhaar login and animal lifecycle timeline
- Subsidy recommendations for livestock support schemes
- Owner dashboard with realistic cattle and buffalo sample records
- Leaflet GIS breed distribution map
- QR code generation, WhatsApp/SMS integration points, offline sync endpoint, PDF animal passport

## API Summary

All API routes are under `/api`.

- `POST /register`, `POST /login`
- `POST /animals`, `GET /animals`, `GET /animals/{id}`
- `GET /health`, `GET /model-status`, `POST /predict`
- `POST /vaccination`, `GET /vaccination/{animal_id}`
- `POST /breeding`, `GET /breeding/{animal_id}`
- `POST /health`, `GET /health/{animal_id}`
- `GET /dashboard`, `GET /locations`

Prediction returns `No trained model found.` when artifacts are missing, `Unsupported image.` for invalid uploads, and `Unknown Breed` below 70% confidence. See [docs/API.md](docs/API.md), [docs/DATASET.md](docs/DATASET.md), and [docs/TRAINING.md](docs/TRAINING.md).

## Prediction JSON

`POST /api/predict-breed` returns the trained model result plus metadata:

```json
{
  "species": "Buffalo",
  "breed": "Murrah",
  "confidence": 98.7,
  "origin": "Haryana/Punjab",
  "native_state": "Haryana/Punjab",
  "milk_yield": "18-30 litres/day",
  "description": "...",
  "characteristics": ["Jet black coat", "Curled horns"],
  "facts": ["..."],
  "scientific_name": "Bubalus bubalis",
  "breed_image": "/static/breeds/Murrah.jpg"
}
```
