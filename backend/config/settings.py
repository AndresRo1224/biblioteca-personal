"""Configuración del backend. Lo sensible se lee de variables de entorno (Tabla 8 del manual técnico)."""
import os
import sys
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def lista(nombre, defecto=""):
    return [x.strip() for x in os.getenv(nombre, defecto).split(",") if x.strip()]


VERSION = "1.0.0"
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
    "persistencia",
    "cuentas",
    "biblioteca",
    "catalogo",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

# Los datos viven en MongoDB Atlas y se manejan con PyMongo; Django no usa su ORM.
DATABASES = {}
MONGODB_URI = os.getenv("MONGODB_URI", "")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "biblioteca")
EJECUTANDO_PRUEBAS = len(sys.argv) > 1 and sys.argv[1] == "test"
USAR_MONGOMOCK = EJECUTANDO_PRUEBAS or os.getenv("USAR_MONGOMOCK", "False").lower() == "true"

# Contraseñas con PBKDF2, el algoritmo predeterminado de Django (RNF-03).
PASSWORD_HASHERS = ["django.contrib.auth.hashers.PBKDF2PasswordHasher"]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework_simplejwt.authentication.JWTStatelessUserAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "UNAUTHENTICATED_USER": None,
    "EXCEPTION_HANDLER": "config.errores.manejador",
    # Búsqueda en catálogos externos: hasta 60 consultas por minuto por usuario.
    "DEFAULT_THROTTLE_RATES": {"catalogo": "60/min"},
}

# Tokens: 5 minutos el de acceso y 1 día el de renovación, valores por defecto de Simple JWT (Tabla 10).
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=5),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "AUTH_HEADER_TYPES": ("Bearer",),
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
    "UPDATE_LAST_LOGIN": False,
}

# Solo el dominio del frontend puede consultar la API (Tabla 15).
CORS_ALLOWED_ORIGINS = lista("CORS_ALLOWED_ORIGINS", "http://localhost:5173")

LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_CONTENT_TYPE_NOSNIFF = True

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"consola": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["consola"], "level": "INFO"},
}
