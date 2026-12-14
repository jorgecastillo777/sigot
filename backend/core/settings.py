"""
Configuración principal de SIGOT (Sistema Integral de Gestión para Operadores Turísticos).

Los valores sensibles se leen de variables de entorno:
- En local, desde el archivo backend/.env (copie .env.example).
- En Render, desde las variables definidas en render.yaml o en el panel del servicio.
"""

import sys
from datetime import timedelta
from pathlib import Path

import dj_database_url
from decouple import Csv, config

from .db_local import url_postgres_local

BASE_DIR = Path(__file__).resolve().parent.parent
TESTING = "pytest" in sys.modules or (len(sys.argv) > 1 and sys.argv[1] == "test")


def normalizar_url(valor: str) -> str:
    """Convierte 'mi-sitio.onrender.com' en 'https://mi-sitio.onrender.com' y quita la barra final."""
    valor = (valor or "").strip().rstrip("/")
    if valor and not valor.startswith(("http://", "https://")):
        valor = f"https://{valor}"
    return valor


# --- Seguridad básica --------------------------------------------------------
SECRET_KEY = config("SECRET_KEY", default="django-insecure-solo-para-desarrollo-local-cambiar")
DEBUG = config("DEBUG", default=False, cast=bool)

ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())
RENDER_EXTERNAL_HOSTNAME = config("RENDER_EXTERNAL_HOSTNAME", default="")
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

# URL pública del frontend (enlaces de correos y retorno de la pasarela de pagos).
FRONTEND_URL = normalizar_url(config("FRONTEND_URL", default="http://localhost:5173"))

CORS_ALLOWED_ORIGINS = [
    normalizar_url(origen)
    for origen in config("CORS_ALLOWED_ORIGINS", default=FRONTEND_URL, cast=Csv())
    if origen.strip()
]
if DEBUG:
    CORS_ALLOWED_ORIGINS += ["http://localhost:5173", "http://127.0.0.1:5173"]

CSRF_TRUSTED_ORIGINS = [f"https://{RENDER_EXTERNAL_HOSTNAME}"] if RENDER_EXTERNAL_HOSTNAME else []
# Permite el frontend aunque Render le agregue un sufijo al nombre (ej. sigot-web-x1y2.onrender.com)
CORS_ALLOWED_ORIGIN_REGEXES = config("CORS_ALLOWED_ORIGIN_REGEXES", default="", cast=Csv())
CORS_EXPOSE_HEADERS = ["Content-Disposition"]

# --- Aplicaciones ------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "whitenoise.runserver_nostatic",
    "django.contrib.staticfiles",
    # Terceros
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "django_filters",
    "corsheaders",
    "drf_spectacular",
    "anymail",
    # SIGOT
    "apps.comun",
    "apps.usuarios",
    "apps.destinos",
    "apps.servicios",
    "apps.paquetes",
    "apps.ofertas",
    "apps.itinerarios",
    "apps.seguros",
    "apps.reservas",
    "apps.pagos",
    "apps.capacitaciones",
    "apps.reportes",
    "apps.turismo",
    "apps.chatbot",
]

MIDDLEWARE = [
    "apps.comun.middleware.HealthCheckMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "core.urls"
WSGI_APPLICATION = "core.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# --- Base de datos -----------------------------------------------------------
# PostgreSQL en todos los entornos:
# - Producción (Render): Supabase, con la URL del "Session pooler" en DATABASE_URL.
# - Local y pruebas: si DATABASE_URL está vacío, un PostgreSQL portátil (pgserver) en backend/.pgdata.
# Las tablas de SIGOT viven en el esquema "public"; las del modelo de turismo, en el esquema "turismo".
DATABASE_URL = config("DATABASE_URL", default="")
DATABASES = {
    "default": dj_database_url.parse(
        DATABASE_URL or url_postgres_local(BASE_DIR), conn_max_age=60, conn_health_checks=True
    )
}
DATABASES["default"]["ATOMIC_REQUESTS"] = True  # cada petición es una transacción: todo o nada
DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True  # compatible con el pooler de Supabase

# Script del modelo de turismo (el mismo que se pega en el SQL Editor de Supabase).
ESQUEMA_SQL = BASE_DIR / "scripts" / "supabase_turismo_madrevieja.sql"
TERRITORIO_SQL = BASE_DIR / "scripts" / "valle_del_cauca_territorio.sql"  # 42 municipios (idempotente)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Autenticación -----------------------------------------------------------
AUTH_USER_MODEL = "usuarios.Usuario"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
PASSWORD_RESET_TIMEOUT = 60 * 60  # El enlace de recuperación vence en 1 hora.

# --- Internacionalización ----------------------------------------------------
LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True

# --- Archivos estáticos y multimedia ------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# El disco de Render es efímero: en producción las imágenes se guardan en Cloudinary.
CLOUDINARY_URL = config("CLOUDINARY_URL", default="")
STORAGES = {
    "default": {
        "BACKEND": "apps.comun.storage.CloudinaryMediaStorage"
        if CLOUDINARY_URL and not TESTING
        else "django.core.files.storage.FileSystemStorage"
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG or TESTING
        else "whitenoise.storage.CompressedStaticFilesStorage"
    },
}
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

# --- Django REST Framework ---------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticatedOrReadOnly",),
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "apps.comun.filters.BusquedaSinTildes",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "apps.comun.pagination.Paginacion",
    "PAGE_SIZE": 12,
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.comun.exceptions.manejador_excepciones",
    "COERCE_DECIMAL_TO_STRING": False,
    "DEFAULT_THROTTLE_RATES": {"auth": "10/min", "chatbot": "30/min"},
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

SPECTACULAR_SETTINGS = {
    "ENABLE_DJANGO_DEPLOY_CHECK": False,
    "TITLE": "SIGOT API",
    "DESCRIPTION": (
        "API del Sistema Integral de Gestión para Operadores Turísticos. "
        "Autentíquese en /api/v1/auth/login/ y use el botón Authorize con 'Bearer <token>'."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
    "SCHEMA_PATH_PREFIX": r"/api/v1",
}

# --- Correo electrónico ------------------------------------------------------
# Render (plan gratis) bloquea SMTP: en producción se usa la API HTTP de Brevo.
# En local puede usarse SMTP (por ejemplo Gmail con contraseña de aplicación).
DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="SIGOT <no-reply@sigot.local>")
BREVO_API_KEY = config("BREVO_API_KEY", default="")
EMAIL_HOST = config("EMAIL_HOST", default="")
if TESTING:
    EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
elif BREVO_API_KEY:
    EMAIL_BACKEND = "anymail.backends.brevo.EmailBackend"
    ANYMAIL = {"BREVO_API_KEY": BREVO_API_KEY}
elif EMAIL_HOST:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_PORT = config("EMAIL_PORT", default=587, cast=int)
    EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=True, cast=bool)
    EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
    EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
EMAIL_TIMEOUT = 15

# --- Pasarela de pagos Wompi (Colombia, COP) ---------------------------------
WOMPI_PUBLIC_KEY = config("WOMPI_PUBLIC_KEY", default="")
WOMPI = {
    "PUBLIC_KEY": WOMPI_PUBLIC_KEY,
    "PRIVATE_KEY": config("WOMPI_PRIVATE_KEY", default=""),
    "INTEGRITY_SECRET": config("WOMPI_INTEGRITY_SECRET", default=""),
    "EVENTS_SECRET": config("WOMPI_EVENTS_SECRET", default=""),
    "CHECKOUT_URL": "https://checkout.wompi.co/p/",
    # Las llaves pub_prod_ usan producción; las pub_test_ usan el sandbox.
    "API_URL": "https://production.wompi.co/v1"
    if WOMPI_PUBLIC_KEY.startswith("pub_prod_")
    else "https://sandbox.wompi.co/v1",
}

# --- Reglas de negocio de SIGOT ----------------------------------------------
SIGOT = {
    "MONEDA": "COP",
    "MIN_PERSONAS_GRUPO": 6,  # Desde 6 personas la reserva es grupal.
    "WHATSAPP_CONTACTO": config("WHATSAPP_CONTACTO", default=""),
    "DIAS_VIGENCIA_COTIZACION": 15,
}

# --- Seguridad en producción -------------------------------------------------
X_FRAME_OPTIONS = "DENY"
if not DEBUG and not TESTING:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = config("SECURE_SSL_REDIRECT", default=True, cast=bool)
    SECURE_REDIRECT_EXEMPT = [r"^api/health/$"]
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True

if TESTING:
    PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
    MEDIA_ROOT = BASE_DIR / "media_test"

# --- Registro de eventos (visible en los logs de Render) ----------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {"sigot": {"handlers": ["console"], "level": "INFO", "propagate": False}},
}

# HSTS preload no aplica a subdominios de onrender.com
SILENCED_SYSTEM_CHECKS = ["security.W021"]
