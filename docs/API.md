# REST API

Base URL: `http://127.0.0.1:5000/api`

## Health

`GET /health`

Returns:

```json
{
  "status": "ok",
  "service": "animal-breed-classifier"
}
```

## Model Status

`GET /model-status`

Returns whether the trained Keras classifier and label encoders are loaded.

```json
{
  "model_status": "Real Model Loaded",
  "species_model_loaded": true,
  "breed_model_loaded": true,
  "fallback_active": false,
  "pipeline": "EfficientNet transfer learning multi-head classifier"
}
```

If artifacts are missing, `model_status` is `No trained model found.` and predictions do not guess.

## Prediction

`POST /predict`

Multipart form data:

- `image`: JPG, PNG, WEBP, or BMP livestock image

Response fields:

- `species`
- `breed`
- `confidence`
- `origin`
- `milk_yield`
- `description`
- `characteristics`
- `average_weight`
- `climate`
- `purpose`
- `interesting_facts`
- `facts`
- `scientific_name`
- `native_state`
- `breed_image`
- `prediction_time_ms`
- `model_used`
- `model_status`
- `species_confidence`
- `breed_confidence`

Behavior:

- Species and breed are predicted by the trained Keras model.
- Confidence below 70% returns `Unknown Breed`.
- Missing model artifacts return `No trained model found`.
- Invalid uploads return `Unsupported image.`

`POST /predict-breed` is retained as a compatibility alias for `POST /predict`.

## Auth

- `POST /register` creates admin, FLW, or owner users.
- `POST /login` accepts `email` or `aadhaar_number` plus `password`, and returns a JWT.

## Animals

- `POST /animals` accepts multipart animal registration data and optional image.
- `GET /animals` returns role-scoped animals.
- `GET /animals/{id}` returns animal details, lifecycle timeline, and subsidy recommendations.

## Livestock Records

- `POST /vaccination`, `GET /vaccination/{animal_id}`, `PUT /vaccination/{id}`, `DELETE /vaccination/{id}`
- `POST /breeding`, `GET /breeding/{animal_id}`
- `POST /health`, `GET /health/{animal_id}`

## Dashboards

- `GET /dashboard` returns owner animal list or staff/admin summary cards.
- `GET /locations?district=&breed=` returns Leaflet marker data.
- `GET /reminders` returns upcoming vaccination and delivery reminders.
- `GET /reports/passport/{animal_id}` exports an animal digital passport PDF.
- `POST /offline-sync` accepts queued offline records for later processing.
