import os
import tempfile
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.getenv("IMAGEBASEDPROJECT_DATA_DIR") or tempfile.gettempdir()) / "imagebasedproject"
load_dotenv(BASE_DIR / ".env")


def database_url():
    url = os.getenv("DATABASE_URL")
    mongo_url = os.getenv("MONGO_URI")
    if mongo_url and not url:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{(DATA_DIR / 'livestock.db').as_posix()}"
    if not url:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{(DATA_DIR / 'livestock.db').as_posix()}"
    if url.startswith(("postgres://", "postgresql://")) and os.getenv("ALLOW_POSTGRES", "").lower() not in {"1", "true", "yes"}:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{(DATA_DIR / 'livestock.db').as_posix()}"
    if url.startswith("sqlite:///") and url != "sqlite:///:memory:":
        path = Path(url.removeprefix("sqlite:///"))
        if not path.is_absolute():
            resolved = (DATA_DIR / path).resolve()
            resolved.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{resolved.as_posix()}"
    return url


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "sih-local-development-secret-key-change-in-production")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "sih-local-jwt-secret-key-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=12)
    SQLALCHEMY_DATABASE_URI = database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", str(BASE_DIR / "uploads"))
    QR_FOLDER = os.getenv("QR_FOLDER", "generated/qr")
    REPORT_FOLDER = os.getenv("REPORT_FOLDER", "generated/reports")
    ANIMAL_FALLBACK_FILE = os.getenv("ANIMAL_FALLBACK_FILE", str(BASE_DIR / "animals.json"))
    MAX_CONTENT_LENGTH = 12 * 1024 * 1024
