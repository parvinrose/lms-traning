"""
Django settings for driveflex_admin_dashboard_v2 project.
Admin Dashboard module for DriveFlex Hub (Django + FastAPI).
"""

from pathlib import Path

# ======================================================
# Base Directory
# ======================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# ======================================================
# Security
# ======================================================

SECRET_KEY = "django-insecure-change-this-key-before-deploying"

DEBUG = True

ALLOWED_HOSTS = ["*"]

# ======================================================
# Installed Apps
# ======================================================

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "dashboard",
]

# ======================================================
# Middleware
# ======================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# ======================================================
# URL Configuration
# ======================================================

ROOT_URLCONF = "driveflex_admin_dashboard_v2.urls"

# ======================================================
# Templates
# ======================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "dashboard" / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# ======================================================
# WSGI
# ======================================================

WSGI_APPLICATION = "driveflex_admin_dashboard_v2.wsgi.application"

# ======================================================
# Database (MySQL)
# ======================================================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "home_db",
        "USER": "root",
        "PASSWORD": "123456",
        "HOST": "localhost",
        "PORT": "3306",
    }
}

# ======================================================
# SQLAlchemy Database URL (FastAPI)
# ======================================================

SQLALCHEMY_DATABASE_URL = (
    "mysql+pymysql://root:123456@localhost:3306/home_db"
)

# ======================================================
# Password Validators
# ======================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# ======================================================
# Internationalization
# ======================================================

LANGUAGE_CODE = "en-us"

TIME_ZONE = "Asia/Kolkata"

USE_I18N = True

USE_TZ = True

# ======================================================
# Static Files
# ======================================================

STATIC_URL = "/static/"

STATICFILES_DIRS = [
    BASE_DIR / "dashboard" / "static",
]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/admin/login/"

# ======================================================
# FastAPI Configuration
# ======================================================

APP_NAME = "DriveFlex Email Internal Home Dashboard API"

APP_VERSION = "1.0.0"

API_PREFIX = "/api"

DEFAULT_PAGE_SIZE = 10

MAX_PAGE_SIZE = 100

ALLOWED_ORIGINS = [
    "*",
]

API_TITLE = APP_NAME

API_DESCRIPTION = "DriveFlex Email Home Dashboard API"

API_CONTACT = {
    "name": "DriveFlex Team",
    "email": "support@driveflex.com",
}

ENABLE_DOCS = True

ENABLE_REDOC = True

# ======================================================
# JWT Authentication
# ======================================================

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ======================================================
# Dashboard Settings
# ======================================================

DASHBOARD_RECENT_LIMIT = 10

# ======================================================
# CORS
# ======================================================

CORS_ALLOW_CREDENTIALS = True

# ======================================================
# Upload Settings
# ======================================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"

MAX_UPLOAD_SIZE = 10 * 1024 * 1024

# ======================================================
# Pagination
# ======================================================

DEFAULT_LIMIT = 10

MAX_LIMIT = 100