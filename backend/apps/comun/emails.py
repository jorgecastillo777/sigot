"""Envío de correos con la plantilla de SIGOT. Un fallo de envío nunca rompe el flujo principal."""

import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

logger = logging.getLogger("sigot.emails")


def enviar_correo(
    asunto,
    destinatarios,
    titulo,
    mensaje,
    detalles=None,
    boton_texto=None,
    boton_url=None,
    adjuntos=None,
    fallar_silenciosamente=True,
):
    """
    detalles: lista de tuplas (etiqueta, valor) que se muestran en una tabla.
    adjuntos: lista de tuplas (nombre_archivo, contenido_bytes, tipo_mime).
    """
    if isinstance(destinatarios, str):
        destinatarios = [destinatarios]
    destinatarios = [d for d in destinatarios or [] if d]
    if not destinatarios:
        return False

    contexto = {
        "titulo": titulo,
        "mensaje": mensaje,
        "detalles": detalles or [],
        "boton_texto": boton_texto,
        "boton_url": boton_url,
        "frontend_url": settings.FRONTEND_URL,
    }
    correo = EmailMultiAlternatives(
        subject=f"SIGOT | {asunto}",
        body=render_to_string("emails/notificacion.txt", contexto),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=destinatarios,
    )
    correo.attach_alternative(render_to_string("emails/notificacion.html", contexto), "text/html")
    for nombre, contenido, tipo in adjuntos or []:
        correo.attach(nombre, contenido, tipo)
    try:
        correo.send()
        return True
    except Exception:  # noqa: BLE001
        logger.exception("No se pudo enviar el correo '%s' a %s", asunto, destinatarios)
        if not fallar_silenciosamente:
            raise
        return False
