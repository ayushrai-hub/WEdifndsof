import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    # Flask
    SECRET_KEY: str = os.environ.get("FLASK_SECRET_KEY", "change-me")
    ENV: str = os.environ.get("FLASK_ENV", "development")

    # DB (SQLite only)
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "sqlite:////data/ppa.db")
    SQLALCHEMY_DATABASE_URI: str = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False

    # CORS
    CORS_ORIGINS: list[str] = field(
        default_factory=lambda: (
            os.environ.get("CORS_ORIGINS", "").split(",")
            if os.environ.get("CORS_ORIGINS")
            else [
                "http://localhost:5173",
                "http://127.0.0.1:5173",
                "http://localhost:8080",
                "http://127.0.0.1:8080",
            ]
        )
    )

    # JWT (separate namespaces/secrets to enforce hard boundary)
    ADMIN_JWT_SECRET: str = os.environ.get("ADMIN_JWT_SECRET", "admin-jwt-change-me")
    USER_JWT_SECRET: str = os.environ.get("USER_JWT_SECRET", "user-jwt-change-me")
    JWT_ISSUER: str = os.environ.get("JWT_ISSUER", "ppa-local")
    JWT_ACCESS_TTL_SECONDS: int = int(os.environ.get("JWT_ACCESS_TTL_SECONDS", "3600"))

    # Redis (caching + celery broker/backend)
    REDIS_URL: str = os.environ.get("REDIS_URL", "redis://redis:6379/0")

    # Uploads
    UPLOAD_DIR: str = os.environ.get("UPLOAD_DIR", "/data/uploads")
    MAX_UPLOAD_MB: int = int(os.environ.get("MAX_UPLOAD_MB", "16"))

