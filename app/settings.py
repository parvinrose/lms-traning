"""
settings.py
-----------
Centralized application configuration - plain Python variables,
Django-style. Nothing else in the codebase should hardcode config
values; import them from here instead, so every setting lives in
exactly one place.

Override any value by setting the matching environment variable
before running the app, e.g.:
    export SECRET_KEY="your-real-secret-key"
    export DATABASE_URL="mysql+pymysql://root:pass@localhost:3306/driveflex_hub"
"""

import os

# ------------------------------------------------------------------
# App
# ------------------------------------------------------------------
APP_NAME = "DriveFlex Hub - Customer Rental Dashboard API"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "True") == "True"

# ------------------------------------------------------------------
# Database
# ------------------------------------------------------------------
# SQLite by default for zero-config local testing. Override via env
# var to point at the shared MySQL database, e.g.:
# DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/driveflex_hub


# DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./driveflex_rentals.db")

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'RentalDashboard_db',
        'USER': 'root',
        'PASSWORD': '123456',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}

# ------------------------------------------------------------------
# Auth / JWT
# ------------------------------------------------------------------
# SECURITY: this default is for local development ONLY. Always set a
# real SECRET_KEY via environment variable before deploying
# (e.g. `openssl rand -hex 32`).
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-secret-change-this-in-production")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# ------------------------------------------------------------------
# CORS
# ------------------------------------------------------------------
# Comma-separated list of allowed origins, e.g.
# "http://localhost:5173,https://app.driveflexhub.com"
# Use "*" to allow all origins (fine for local dev).
_cors_raw = os.getenv("CORS_ORIGINS", "*")
if _cors_raw.strip() == "*":
    CORS_ORIGINS = ["*"]
else:
    CORS_ORIGINS = [origin.strip() for origin in _cors_raw.split(",") if origin.strip()]
