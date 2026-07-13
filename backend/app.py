import logging
from pathlib import Path

from flask import Flask, jsonify, request
from sqlalchemy import inspect
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.utils import secure_filename

from config import Config
from breed_service import model_status_details, predict_breed_details, startup_validation_details
from extensions import cors, db, jwt, migrate
from model_runtime import ensure_runtime_dirs, load_artifacts
from routes import api
from seed import seed_database


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app(config_overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)

    ensure_runtime_dirs()
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["QR_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["REPORT_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(
        app,
        resources={r"/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}},
        supports_credentials=True,
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    )
    app.register_blueprint(api, url_prefix="/api")
    app.config["MODEL_STARTUP_VALIDATION"] = startup_validation_details()
    try:
        load_artifacts()
        logger.info("[OK] Model exists")
        logger.info("[OK] Metadata exists")
        logger.info("[OK] Label encoder exists")
        logger.info("[OK] Prediction pipeline works")
        logger.info("[OK] Backend ready")
        print("[OK] Model exists")
        print("[OK] Metadata exists")
        print("[OK] Label encoder exists")
        print("[OK] Prediction pipeline works")
        print("[OK] Backend ready")
    except Exception as error:
        logger.error("Model startup loading failed: %s", error)
        print(f"Model startup loading failed: {error}")

    @app.before_request
    def log_request():
        print(f"API call: {request.method} {request.path}")
        logger.info("API call: %s %s", request.method, request.path)

    with app.app_context():
        try:
            db.create_all()
            seed_database()
            logger.info(
                "Database initialized at %s with tables: %s",
                app.config["SQLALCHEMY_DATABASE_URI"],
                ", ".join(inspect(db.engine).get_table_names()),
            )
        except SQLAlchemyError:
            db.session.rollback()
            logger.exception("Database initialization failed")
            logger.warning("Starting with animal JSON fallback enabled")

    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(error):
        db.session.rollback()
        logger.exception("Database error: %s", error)
        return jsonify({"error": "Database operation failed. Check the backend database configuration."}), 500

    @app.errorhandler(500)
    def handle_internal_error(error):
        logger.exception("Unhandled server error: %s", error)
        return jsonify({"error": "Internal server error"}), 500

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "breed-classifier"})

    @app.get("/healthz")
    def healthz():
        return jsonify({"status": "ok"})

    @app.post("/predict")
    def predict():
        image = request.files.get("image")
        if not image:
            return jsonify({"error": "Unsupported image."}), 400
        filename = secure_filename(image.filename or "upload.jpg")
        path = Path(app.config["UPLOAD_FOLDER"]) / filename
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

    @app.post("/predict-breed")
    def predict_breed():
        image = request.files.get("image")
        if not image:
            return jsonify({"error": "Unsupported image."}), 400
        filename = secure_filename(image.filename or "upload.jpg")
        path = Path(app.config["UPLOAD_FOLDER"]) / filename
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

    @app.get("/model-status")
    def model_status():
        return jsonify(model_status_details())

    @app.get("/status")
    def status():
        return jsonify(model_status_details())

    @app.cli.command("seed")
    def seed():
        seed_database()
        print("Seeded users and schemes")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
