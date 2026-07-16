"""
Django settings for driveflex_admin_dashboard_v2 project.
Admin Dashboard module for DriveFlex Hub (Django + FastAPI).
"""

from pathlib import Path

# --------------------------------------------------
# Base Directory
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent


# --------------------------------------------------
# Security
# --------------------------------------------------

SECRET_KEY = "django-insecure-change-this-key-before-deploying"

DEBUG = True

ALLOWED_HOSTS = ["*"]


# --------------------------------------------------
# Installed Apps
# --------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "dashboard",
]


# --------------------------------------------------
# Middleware
# --------------------------------------------------

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# --------------------------------------------------
# URL Configuration
# --------------------------------------------------

ROOT_URLCONF = "driveflex_admin_dashboard_v2.urls"


# --------------------------------------------------
# Templates
# --------------------------------------------------

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",

        "DIRS": [
            BASE_DIR / "dashboard" / "templates"
        ],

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


# --------------------------------------------------
# WSGI
# --------------------------------------------------

WSGI_APPLICATION = (
    "driveflex_admin_dashboard_v2.wsgi.application"
)


# --------------------------------------------------
# Database (MySQL)
# --------------------------------------------------

DATABASES = {

    "default": {

        "ENGINE": "django.db.backends.mysql",

        "NAME": "color_db",

        "USER": "root",

        "PASSWORD": "123456",

        "HOST": "localhost",

        "PORT": "3306",
    }
}



# --------------------------------------------------
# SQLAlchemy Database URL (FastAPI)
# --------------------------------------------------

SQLALCHEMY_DATABASE_URL = (
    "mysql+pymysql://root:123456@localhost:3306/color_db"
)



# --------------------------------------------------
# Password Validators
# --------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [

    {
        "NAME":
        "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },

    {
        "NAME":
        "django.contrib.auth.password_validation.MinimumLengthValidator",
    },

    {
        "NAME":
        "django.contrib.auth.password_validation.CommonPasswordValidator",
    },

    {
        "NAME":
        "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]



# --------------------------------------------------
# Internationalization
# --------------------------------------------------

LANGUAGE_CODE = "en-us"

TIME_ZONE = "Asia/Kolkata"

USE_I18N = True

USE_TZ = True



# --------------------------------------------------
# Static Files
# --------------------------------------------------

STATIC_URL = "static/"


STATICFILES_DIRS = [

    BASE_DIR / "dashboard" / "static"

]


DEFAULT_AUTO_FIELD = (
    "django.db.models.BigAutoField"
)


LOGIN_URL = "/admin/login/"



# ==================================================
# FastAPI Configuration
# ==================================================

APP_NAME = "Vehicle Colour API"

APP_VERSION = "1.0.0"


API_PREFIX = "/api"


API_TITLE = APP_NAME


API_DESCRIPTION = (
    "Vehicle Colour Detection and Management API"
)



API_CONTACT = {

    "name": "DriveFlex Team",

    "email": "support@driveflex.com",
}



DEFAULT_PAGE_SIZE = 10

MAX_PAGE_SIZE = 100



# ==================================================
# CORS Configuration
# ==================================================

# Used by FastAPI main.py
# from settings import CORS_ORIGINS

CORS_ORIGINS = [

    "http://localhost:3000",

    "http://127.0.0.1:3000",

    "http://localhost:5173",

    "http://127.0.0.1:5173",

]



# Development mode allow all

ALLOWED_ORIGINS = ["*"]


CORS_ALLOW_CREDENTIALS = True


CORS_ALLOW_ALL_ORIGINS = True



# ==================================================
# Frontend Configuration
# ==================================================

FRONTEND_ORIGIN = (
    "http://localhost:5173"
)



# ==================================================
# Documentation
# ==================================================

ENABLE_DOCS = True

ENABLE_REDOC = True



# ==================================================
# API Settings
# ==================================================

API_TIMEOUT = 30


DEFAULT_RESPONSE_LIMIT = 20