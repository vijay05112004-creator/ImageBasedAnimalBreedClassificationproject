# Architecture

The system is split into five deployable areas:

- `frontend`: React, Tailwind CSS, Axios, React Router, and Leaflet.
- `backend`: Flask REST API with SQLAlchemy, JWT auth, QR generation, PDF export, and livestock management endpoints.
- `ml`: TensorFlow/Keras EfficientNetB0 training and OpenCV-based inference.
- `database`: PostgreSQL schema and seed scripts.
- `docs`: API and project notes for SIH submission.

## Role Model

`users.role` controls authorization:

- `admin`: all records, dashboard oversight, delete vaccination records.
- `flw`: field animal registration and livestock record entry.
- `owner`: Aadhaar login and own-animal timeline access.

## ML Flow

1. FLW uploads an animal image.
2. `/api/predict` stores the image and calls `ml/predict.py`.
3. The trained EfficientNetB0 model returns breed and confidence.
4. Registration stores the image path, breed, confidence, and timeline event.

## Innovative Features

QR codes and digital passports are generated server-side. SMS and WhatsApp alert integration points are represented by reminder payloads and can be connected to Twilio credentials in production. Offline sync accepts queued field payloads from mobile clients.
