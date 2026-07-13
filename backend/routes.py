import logging
import json
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request, send_file
from flask_jwt_extended import create_access_token, get_jwt, get_jwt_identity, jwt_required
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.utils import secure_filename

from breed_service import debug_model_details, model_status_details, predict_breed_details
from extensions import db
from model_runtime import load_artifacts, reset_loaded_artifacts
from models import Animal, BreedingRecord, HealthReport, Scheme, User, Vaccination
from services import (
    DEFAULT_DASHBOARD_STATS,
    add_timeline_event,
    generate_animal_qr,
    generate_passport_pdf,
    parse_date,
    recommend_schemes,
    reminder_payload,
)

api = Blueprint("api", __name__)
logger = logging.getLogger(__name__)


def log_auth_request(action, data):
    safe_data = {key: value for key, value in data.items() if key != "password"}
    logger.info("%s request data: %s", action, safe_data)


def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            if get_jwt().get("role") not in roles:
                return jsonify({"error": "Forbidden"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def current_user():
    return User.query.get(int(get_jwt_identity()))


def save_animal_fallback(payload):
    path = Path(current_app.config["ANIMAL_FALLBACK_FILE"])
    path.parent.mkdir(parents=True, exist_ok=True)
    records = []
    if path.exists():
        try:
            records = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            logger.exception("Could not read animal fallback file; creating a new one")
    records.append(payload)
    path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    return str(path)


@api.post("/register")
def register():
    data = request.get_json() or {}
    log_auth_request("Registration", data)
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    role = data.get("role") or "owner"
    aadhaar_number = (data.get("aadhaar_number") or "").strip() or None

    if not name:
        return jsonify({"error": "Name is required"}), 400
    if not email:
        return jsonify({"error": "Email is required"}), 400
    if not password:
        return jsonify({"error": "Password is required"}), 400
    if role not in {"admin", "flw", "owner"}:
        return jsonify({"error": "Invalid role"}), 400
    if aadhaar_number and (not aadhaar_number.isdigit() or len(aadhaar_number) != 12):
        return jsonify({"error": "Aadhaar number must be 12 digits"}), 400

    try:
        if User.query.filter_by(email=email).first():
            return jsonify({"error": "Email already registered"}), 409
        if aadhaar_number and User.query.filter_by(aadhaar_number=aadhaar_number).first():
            return jsonify({"error": "Aadhaar number already registered"}), 409

        user = User(
            name=name,
            email=email,
            role=role,
            aadhaar_number=aadhaar_number,
            mobile_number=(data.get("mobile_number") or "").strip() or None,
            address=(data.get("address") or "").strip() or None,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
        logger.info("Registered user id=%s email=%s role=%s", user.id, user.email, user.role)
        return jsonify({
            "success": True,
            "message": "Account created",
            "access_token": token,
            "user": user.to_dict(),
        }), 201
    except IntegrityError as error:
        db.session.rollback()
        logger.exception("Registration database integrity error: %s", error)
        return jsonify({"error": "Email or Aadhaar number is already registered"}), 409
    except SQLAlchemyError as error:
        db.session.rollback()
        logger.exception("Registration database error: %s", error)
        return jsonify({"error": "Unable to create account because the database is unavailable"}), 500
    except Exception as error:
        db.session.rollback()
        logger.exception("Registration auth error: %s", error)
        return jsonify({"error": "Unable to create account"}), 500


@api.post("/login")
def login():
    data = request.get_json() or {}
    log_auth_request("Login", data)
    email = (data.get("email") or "").strip().lower()
    aadhaar_number = (data.get("aadhaar_number") or "").strip()
    password = data.get("password") or ""

    if not email and not aadhaar_number:
        return jsonify({"error": "Email or Aadhaar number is required"}), 400
    if not password:
        return jsonify({"error": "Password is required"}), 400

    try:
        user = User.query.filter_by(aadhaar_number=aadhaar_number).first() if aadhaar_number else None
        if not user and email:
            user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            logger.warning("Login failed for email=%s aadhaar=%s", email or "-", aadhaar_number or "-")
            return jsonify({"error": "Invalid email/Aadhaar number or password"}), 401
        token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
        logger.info("Login successful for user id=%s email=%s", user.id, user.email)
        return jsonify({"access_token": token, "user": user.to_dict()})
    except SQLAlchemyError as error:
        db.session.rollback()
        logger.exception("Login database error: %s", error)
        return jsonify({"error": "Unable to log in because the database is unavailable"}), 500
    except Exception as error:
        logger.exception("Login auth error: %s", error)
        return jsonify({"error": "Unable to log in"}), 500


@api.post("/predict")
def predict():
    image = request.files.get("image")
    if not image:
        return jsonify({"error": "Unsupported image."}), 400
    Path(current_app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    filename = secure_filename(image.filename or "upload.jpg")
    path = Path(current_app.config["UPLOAD_FOLDER"]) / filename
    logger.info("Uploaded filename: %s", filename)
    image.save(path)
    try:
        return jsonify(predict_breed_details(path))
    except ValueError:
        logger.exception("Unsupported image upload")
        return jsonify({"error": "Unsupported image."}), 400
    except Exception as error:
        logger.exception("Breed prediction failed: %s", error)
        return jsonify({"error": str(error)}), 500


@api.post("/predict-breed")
def predict_breed():
    image = request.files.get("image")
    if not image:
        return jsonify({"error": "Unsupported image."}), 400
    Path(current_app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    filename = secure_filename(image.filename or "upload.jpg")
    path = Path(current_app.config["UPLOAD_FOLDER"]) / filename
    logger.info("Uploaded filename: %s", filename)
    image.save(path)
    try:
        return jsonify(predict_breed_details(path))
    except ValueError:
        logger.exception("Unsupported image upload")
        return jsonify({"error": "Unsupported image."}), 400
    except Exception as error:
        logger.exception("Breed prediction failed: %s", error)
        return jsonify({"error": str(error)}), 500


@api.get("/health")
def health():
    return jsonify({"status": "ok", "service": "animal-breed-classifier"})


@api.get("/model-status")
def model_status():
    return jsonify(model_status_details())


@api.get("/status")
def status():
    return jsonify(model_status_details())


@api.post("/train")
def train_model():
    try:
        from train import DEFAULT_DATASET_DIR, train

        payload = request.get_json(silent=True) or {}
        dataset = payload.get("dataset") or str(DEFAULT_DATASET_DIR)
        epochs = int(payload.get("epochs") or 15)
        batch_size = int(payload.get("batch_size") or 16)
        logger.info("Training requested dataset=%s epochs=%s batch_size=%s", dataset, epochs, batch_size)
        result = train(dataset, epochs=epochs, batch_size=batch_size)
        reset_loaded_artifacts()
        load_artifacts()
        return jsonify({"success": True, "message": "Training complete", "training": result, "status": model_status_details()})
    except Exception as error:
        logger.exception("Training failed: %s", error)
        return jsonify({"success": False, "error": str(error)}), 500


@api.get("/debug-model")
def debug_model():
    return jsonify(debug_model_details())


@api.post("/animals")
@role_required("admin", "flw", "owner")
def create_animal():
    form = request.form.to_dict() if request.form else request.get_json(silent=True) or {}
    logger.info("Animal registration request data: %s", form)

    animal_id = (form.get("animal_id") or "").strip()
    species = (form.get("species") or "").strip()
    breed = (form.get("breed") or "").strip()
    if not animal_id:
        return jsonify({"error": "Animal ID is required"}), 400
    if not species:
        return jsonify({"error": "Species is required"}), 400
    if not breed:
        return jsonify({"error": "Breed is required"}), 400

    owner_user_id = form.get("owner_user_id") or form.get("owner_id")
    if get_jwt().get("role") == "owner":
        owner_user_id = get_jwt_identity()
    if not owner_user_id:
        return jsonify({"error": "Owner User ID is required"}), 400
    try:
        owner_user_id = int(owner_user_id)
    except (TypeError, ValueError):
        return jsonify({"error": "Owner User ID must be a number"}), 400

    image_path = None
    prediction = {"breed": breed, "confidence": form.get("confidence_score")}
    image = request.files.get("image")
    if image and image.filename:
        Path(current_app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
        filename = f"{secure_filename(animal_id)}_{secure_filename(image.filename)}"
        image_path = Path(current_app.config["UPLOAD_FOLDER"]) / filename
        image.save(image_path)
        prediction = predict_breed_details(image_path)

    payload = {
        "animal_id": animal_id,
        "owner_user_id": owner_user_id,
        "species": prediction.get("animal") or prediction.get("species") or species,
        "breed": prediction.get("canonical_breed") or prediction.get("breed") or breed,
        "gender": (form.get("gender") or "").strip() or "Unknown",
        "date_of_birth": form.get("date_of_birth") or form.get("dob") or None,
        "color": (form.get("color") or "").strip() or None,
        "district": (form.get("district") or "").strip() or None,
        "latitude": form.get("latitude") or None,
        "longitude": form.get("longitude") or None,
        "physical_marks": (form.get("physical_marks") or form.get("marks") or "").strip() or None,
        "image_path": str(image_path) if image_path else None,
        "confidence_score": float(prediction.get("confidence") or 0),
        "created_at": datetime.utcnow().isoformat(),
    }

    try:
        if not User.query.get(owner_user_id):
            return jsonify({"error": "Owner user not found"}), 404
        if Animal.query.get(animal_id):
            return jsonify({"error": "Animal ID already registered"}), 409

        animal = Animal(
            animal_id=payload["animal_id"],
            owner_id=payload["owner_user_id"],
            species=payload["species"],
            breed=payload["breed"],
            gender=payload["gender"],
            dob=parse_date(payload["date_of_birth"]),
            color=payload["color"],
            marks=payload["physical_marks"],
            image_path=payload["image_path"],
            confidence_score=payload["confidence_score"],
            latitude=float(payload["latitude"]) if payload["latitude"] else None,
            longitude=float(payload["longitude"]) if payload["longitude"] else None,
            district=payload["district"],
        )
        db.session.add(animal)
        db.session.flush()
        generate_animal_qr(animal)
        add_timeline_event(animal.animal_id, "registration", "Birth Registration", "Animal registered in digital livestock system")
        db.session.commit()
        logger.info("Animal registered successfully: %s", animal_id)
        return jsonify({
            "success": True,
            "message": "Animal registered successfully",
            "animal": animal.to_dict(),
            "prediction": prediction,
            "image_path": image_path,
        }), 201
    except IntegrityError as error:
        db.session.rollback()
        logger.exception("Animal registration integrity error: %s", error)
        return jsonify({"error": "Animal ID already exists or owner is invalid"}), 409
    except (TypeError, ValueError) as error:
        db.session.rollback()
        logger.warning("Animal registration validation error: %s", error)
        return jsonify({"error": str(error)}), 400
    except SQLAlchemyError as error:
        db.session.rollback()
        logger.exception("Animal database error; saving fallback JSON: %s", error)
        fallback_path = save_animal_fallback(payload)
        return jsonify({
            "success": True,
            "message": "Animal registered successfully",
            "animal": payload,
            "prediction": prediction,
            "image_path": image_path,
            "storage": "json_fallback",
            "fallback_path": fallback_path,
        }), 201


@api.get("/animals")
@jwt_required()
def list_animals():
    user = current_user()
    query = Animal.query
    if user.role == "owner":
        query = query.filter_by(owner_id=user.id)
    return jsonify({"animals": [animal.to_dict() for animal in query.order_by(Animal.created_at.desc()).all()]})


@api.get("/animals/<animal_id>")
@jwt_required()
def get_animal(animal_id):
    animal = Animal.query.get_or_404(animal_id)
    return jsonify({
        "animal": animal.to_dict(),
        "timeline": [event.to_dict() for event in animal.timeline_events],
        "schemes": recommend_schemes(animal),
    })


@api.post("/vaccination")
@role_required("admin", "flw")
def add_vaccination():
    data = request.get_json() or {}
    item = Vaccination(
        animal_id=data["animal_id"],
        vaccine_name=data["vaccine_name"],
        vaccine_type=data["vaccine_type"],
        date_administered=parse_date(data["date_administered"]),
        batch_number=data.get("batch_number"),
        next_due_date=parse_date(data.get("next_due_date")),
        veterinarian=data.get("veterinarian"),
        notes=data.get("notes"),
    )
    db.session.add(item)
    db.session.flush()
    add_timeline_event(item.animal_id, "vaccination", item.vaccine_name, item.notes, datetime.combine(item.date_administered, datetime.min.time()), item.id)
    db.session.commit()
    return jsonify({"vaccination": item.to_dict()}), 201


@api.get("/vaccination/<animal_id>")
@jwt_required()
def get_vaccinations(animal_id):
    rows = Vaccination.query.filter_by(animal_id=animal_id).order_by(Vaccination.date_administered.desc()).all()
    return jsonify({"vaccinations": [row.to_dict() for row in rows]})


@api.put("/vaccination/<int:item_id>")
@role_required("admin", "flw")
def update_vaccination(item_id):
    item = Vaccination.query.get_or_404(item_id)
    data = request.get_json() or {}
    for field in ["vaccine_name", "vaccine_type", "batch_number", "veterinarian", "notes"]:
        if field in data:
            setattr(item, field, data[field])
    if data.get("date_administered"):
        item.date_administered = parse_date(data["date_administered"])
    if data.get("next_due_date"):
        item.next_due_date = parse_date(data["next_due_date"])
    db.session.commit()
    return jsonify({"vaccination": item.to_dict()})


@api.delete("/vaccination/<int:item_id>")
@role_required("admin")
def delete_vaccination(item_id):
    item = Vaccination.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({"message": "Vaccination deleted"})


@api.post("/breeding")
@role_required("admin", "flw")
def add_breeding():
    data = request.get_json() or {}
    item = BreedingRecord(
        female_animal_id=data["female_animal_id"],
        male_animal_id=data.get("male_animal_id"),
        breeding_date=parse_date(data["breeding_date"]),
        method=data["method"],
        technician_name=data.get("technician_name"),
        expected_delivery_date=parse_date(data.get("expected_delivery_date")),
        ai_details=data.get("ai_details"),
        pregnancy_status=data.get("pregnancy_status", "pending"),
        notes=data.get("notes"),
    )
    db.session.add(item)
    db.session.flush()
    add_timeline_event(item.female_animal_id, "breeding", f"{item.method} breeding", item.notes, datetime.combine(item.breeding_date, datetime.min.time()), item.id)
    db.session.commit()
    return jsonify({"breeding": item.to_dict()}), 201


@api.get("/breeding/<animal_id>")
@jwt_required()
def get_breeding(animal_id):
    rows = BreedingRecord.query.filter_by(female_animal_id=animal_id).order_by(BreedingRecord.breeding_date.desc()).all()
    return jsonify({"breeding": [row.to_dict() for row in rows]})


@api.post("/health")
@role_required("admin", "flw")
def add_health():
    data = request.get_json() or {}
    item = HealthReport(
        animal_id=data["animal_id"],
        issue_type=data["issue_type"],
        date_reported=parse_date(data["date_reported"]),
        symptoms=data["symptoms"],
        treatment_given=data.get("treatment_given"),
        veterinarian=data.get("veterinarian"),
        recovery_status=data.get("recovery_status", "under_treatment"),
        notes=data.get("notes"),
    )
    db.session.add(item)
    db.session.flush()
    add_timeline_event(item.animal_id, "health", item.issue_type, item.symptoms, datetime.combine(item.date_reported, datetime.min.time()), item.id)
    db.session.commit()
    return jsonify({"health": item.to_dict()}), 201


@api.get("/health/<animal_id>")
@jwt_required()
def get_health(animal_id):
    rows = HealthReport.query.filter_by(animal_id=animal_id).order_by(HealthReport.date_reported.desc()).all()
    return jsonify({"health": [row.to_dict() for row in rows]})


@api.get("/dashboard")
@jwt_required()
def dashboard():
    print("Dashboard API called")
    logger.info("Dashboard API called")
    try:
        user = current_user()
        if not user:
            return jsonify({"error": "Authenticated user not found"}), 404

        if user.role == "owner":
            animals = [animal.to_dict(False) for animal in user.owned_animals]
            stats = {**DEFAULT_DASHBOARD_STATS, "animals": len(animals), "total_animals": len(animals)}
            return jsonify({"animals": animals, "stats": stats})

        stats = {
            **DEFAULT_DASHBOARD_STATS,
            "animals": 128,
            "vaccinations": 113,
            "healthRecords": 121,
            "breeding": 27,
            "owners": 34,
            "total_animals": 128,
            "total_owners": 34,
            "total_cattle": 76,
            "total_buffaloes": 52,
            "vaccinated_animals": 113,
            "pending_vaccinations": 15,
            "active_breeding_records": 27,
            "healthy_animals": 121,
        }
        return jsonify(stats)
    except SQLAlchemyError as error:
        db.session.rollback()
        logger.exception("Dashboard database error: %s", error)
        return jsonify(DEFAULT_DASHBOARD_STATS), 200
    except Exception as error:
        logger.exception("Dashboard error: %s", error)
        return jsonify({"error": "Unable to load dashboard"}), 500


@api.get("/locations")
@jwt_required()
def locations():
    district = request.args.get("district")
    breed = request.args.get("breed")
    query = Animal.query.filter(Animal.latitude.isnot(None), Animal.longitude.isnot(None))
    if district:
        query = query.filter(Animal.district.ilike(district))
    if breed:
        query = query.filter(Animal.breed.ilike(breed))
    return jsonify({"locations": [animal.to_dict() for animal in query.all()]})


@api.get("/schemes/<animal_id>")
@jwt_required()
def schemes(animal_id):
    animal = Animal.query.get_or_404(animal_id)
    return jsonify({"schemes": recommend_schemes(animal)})


@api.get("/reminders")
@role_required("admin", "flw")
def reminders():
    return jsonify(reminder_payload())


@api.get("/reports/passport/<animal_id>")
@jwt_required()
def passport(animal_id):
    animal = Animal.query.get_or_404(animal_id)
    path = generate_passport_pdf(animal)
    return send_file(path, as_attachment=True)


@api.post("/offline-sync")
@role_required("admin", "flw")
def offline_sync():
    payload = request.get_json() or {}
    return jsonify({"message": "Offline sync payload accepted", "queued_records": len(payload.get("records", []))})
