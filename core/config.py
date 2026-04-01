"""
core/config.py
Centralised settings – all tuneable values live here.
Override any value by setting the matching env-variable (see .env.example).
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # ── App ──────────────────────────────────────────────────────────────
    APP_NAME: str = "FaceTrack"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = False

    # ── Security ─────────────────────────────────────────────────────────
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ALGORITHM: str = "HS256"

    # ── Database ─────────────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite:///./facetrack.db"

    # ── Face Recognition ─────────────────────────────────────────────────
    # Cosine distance threshold: lower → stricter matching
    RECOGNITION_THRESHOLD: float = 0.50
    # Minimum face height/width in pixels to consider a detection valid
    MIN_FACE_SIZE: int = 50
    # Max frames to capture when registering a new person
    CAPTURE_FRAMES: int = 1

    # ── Storage ──────────────────────────────────────────────────────────
    TRAINING_IMAGES_DIR: str = "training_images"
    EXPORT_DIR: str = "exports"

    # ── Email (optional) ─────────────────────────────────────────────────
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    REPORT_RECIPIENTS: List[str] = []

    # ── CORS ─────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
