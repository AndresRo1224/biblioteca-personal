"""Configuración del backend. Todo lo sensible se lee de variables de entorno (Tabla 8 del manual)."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def lista(nombre, defecto=""):
    return [x.strip() for x in os.getenv(nombre, defecto).split(",") if x.strip()]


SECRET_KEY = os.getenv("SECRET_KEY", "clave-solo-para-desarrollo")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
ALLOWED_HOSTS = lista("ALLOWED_HOSTS", "localhost,127.0.0.1")
if os.getenv("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "corsheaders",
    "rest_framework",
    "biblioteca",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

# Los datos viven en MongoDB Atlas (PyMongo); Django no usa su ORM.
DATABASES = {}
MONGODB_URI = os.getenv("MONGODB_URI", "")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "biblioteca")
USAR_MONGOMOCK = os.getenv("USAR_MONGOMOCK", "False").lower() == "true"

PASSWORD_HASHERS = ["django.contrib.auth.hashers.PBKDF2PasswordHasher"]  # RNF-03

# Tokens: 5 minutos el de acceso y 1 día el de renovación (Tabla 10).
JWT_ACCESO_MINUTOS = int(os.getenv("JWT_ACCESO_MINUTOS", "5"))
JWT_RENOVACION_DIAS = int(os.getenv("JWT_RENOVACION_DIAS", "1"))

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["biblioteca.api.autenticacion.AutenticacionJWT"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "UNAUTHENTICATED_USER": None,
    "EXCEPTION_HANDLER": "biblioteca.api.errores.manejador",
}

CORS_ALLOWED_ORIGINS = lista("CORS_ALLOWED_ORIGINS", "http://localhost:5173")
CORS_ALLOWED_ORIGIN_REGEXES = [r"^https://.*\.vercel\.app$"]

LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
