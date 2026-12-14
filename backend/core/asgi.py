"""Punto de entrada ASGI (no se usa en Render, se deja por compatibilidad)."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")

application = get_asgi_application()
