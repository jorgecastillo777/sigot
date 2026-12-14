"""Funciones auxiliares compartidas."""

import secrets
from decimal import ROUND_HALF_UP, Decimal
from urllib.parse import quote

from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify


def generar_codigo(prefijo: str) -> str:
    """Código legible y único, ej. RES-261212-A1B2C3."""
    return f"{prefijo}-{timezone.localdate():%y%m%d}-{secrets.token_hex(3).upper()}"


def slug_unico(instancia, texto: str, campo: str = "slug") -> str:
    """Genera un slug que no se repita en el modelo de la instancia."""
    base = slugify(texto)[:120] or "item"
    slug, numero = base, 2
    modelo = type(instancia)
    while modelo.objects.filter(**{campo: slug}).exclude(pk=instancia.pk).exists():
        slug = f"{base}-{numero}"
        numero += 1
    return slug


def url_absoluta(request, archivo=None, url_externa: str = ""):
    """Devuelve la URL completa de una imagen subida o, si no hay, la URL externa."""
    if archivo:
        try:
            url = archivo.url
        except ValueError:
            url = ""
        if url:
            if url.startswith("/") and request is not None:
                return request.build_absolute_uri(url)
            return url
    return url_externa or None


def redondear(valor) -> Decimal:
    return Decimal(valor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def formato_cop(valor) -> str:
    """Formatea un valor como pesos colombianos: $ 1.250.000"""
    return "$ " + f"{float(valor or 0):,.0f}".replace(",", ".")


def enlace_whatsapp(numero: str = "", mensaje: str = ""):
    """Enlace wa.me con mensaje prellenado. Usa el número general si no se indica otro."""
    numero = (numero or settings.SIGOT.get("WHATSAPP_CONTACTO") or "").strip().lstrip("+")
    if not numero:
        return None
    return f"https://wa.me/{numero}?text={quote(mensaje)}" if mensaje else f"https://wa.me/{numero}"
