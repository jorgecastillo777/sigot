"""
Formato único de errores de la API:
    {"detail": "Mensaje principal para mostrar", "errores": {campo: [mensajes]} | null}
"""

import logging

from django.conf import settings
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import DatabaseError
from django.db.models import ProtectedError, RestrictedError
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("sigot")


def _primer_mensaje(datos, clave_padre=None):
    if isinstance(datos, dict):
        for clave, valor in datos.items():
            mensaje = _primer_mensaje(valor, clave)
            if mensaje:
                return mensaje
    elif isinstance(datos, (list, tuple)):
        for valor in datos:
            mensaje = _primer_mensaje(valor, clave_padre)
            if mensaje:
                return mensaje
    elif datos:
        if clave_padre and clave_padre not in ("non_field_errors", "detail"):
            return f"{clave_padre.replace('_', ' ').capitalize()}: {datos}"
        return str(datos)
    return ""


def manejador_excepciones(exc, context):
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(detail=exc.message_dict if hasattr(exc, "error_dict") else exc.messages)
    if isinstance(exc, (ProtectedError, RestrictedError)):
        return Response(
            {
                "detail": "No se puede eliminar este registro porque tiene información relacionada. "
                "Puede desactivarlo en su lugar.",
                "errores": None,
            },
            status=status.HTTP_409_CONFLICT,
        )

    if isinstance(exc, DatabaseError):  # reglas de la BD (CHECK, UNIQUE, FK, triggers)
        from apps.turismo.api.errores import traducir_error_bd

        traducida = traducir_error_bd(exc, context)
        if traducida is not None:
            return traducida

    respuesta = exception_handler(exc, context)
    if respuesta is None:
        if settings.DEBUG:
            return None  # En desarrollo se muestra la traza completa de Django.
        logger.exception("Error no controlado en %s", context.get("view"), exc_info=exc)
        return Response(
            {"detail": "Ocurrió un error interno. Intente nuevamente.", "errores": None},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    datos = respuesta.data
    if isinstance(datos, dict) and "detail" in datos:
        respuesta.data = {"detail": str(datos["detail"]), "errores": None}
    else:
        respuesta.data = {"detail": _primer_mensaje(datos) or "Solicitud inválida.", "errores": datos}
    return respuesta
