"""Convierte los errores de PostgreSQL (CHECK, UNIQUE, FK y triggers) en respuestas claras de la API.

La base de datos es la fuente de verdad de las reglas del modelo: en vez de repetir cada regla en
Python, aquí se traduce la restricción que falló a un mensaje en español sobre el campo correcto.
"""

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import set_rollback

# restricción -> (campo, mensaje)
MENSAJES = {
    "ck_banco_fotografico_cantidad": ("cantidad_fotos", "No puede ser negativa."),
    "ck_recorrido_ubicacion_latitud": ("latitud_inicio", "Debe estar entre -90 y 90."),
    "ck_recorrido_ubicacion_longitud": ("longitud_inicio", "Debe estar entre -180 y 180."),
    "ck_recorrido_caracterizacion_duracion": ("duracion_minutos", "Debe ser mayor que 0."),
    "ck_recorrido_caracterizacion_distancia": ("distancia_km", "No puede ser negativa."),
    "ck_recorrido_caracterizacion_desnivel": ("desnivel_m", "No puede ser negativo."),
    "ck_recorrido_caracterizacion_altitud": ("altitud_maxima_msnm", "Debe ser mayor o igual a la altitud mínima."),
    "ck_recorrido_caracterizacion_grupo": (
        "cantidad_maxima_visitantes",
        "El mínimo debe ser mayor que 0 y el máximo mayor o igual al mínimo.",
    ),
    "ck_recorrido_caracterizacion_guia": ("visitantes_por_guia", "Debe ser mayor que 0."),
    "ck_recorrido_caracterizacion_franja": ("hora_fin_recomendada", "Debe ser posterior a la hora de inicio."),
    "ck_recorrido_caracterizacion_edad": ("edad_minima_anios", "No puede ser negativa."),
    "ck_recorrido_condicion_comercial_anticipo": ("porcentaje_anticipo", "Debe estar entre 0 y 100."),
    "ck_recorrido_condicion_comercial_comision": ("porcentaje_comision_aliados", "Debe estar entre 0 y 100."),
    "ck_recorrido_condicion_comercial_dias": ("dias_anticipacion_reserva", "No puede ser negativo."),
    "ck_articulacion_potencial_origen": ("descripcion", "Indique un prestador o una descripción."),
    "ck_momento_destacado_orden": ("numero_orden", "Debe estar entre 1 y 3 (máximo tres momentos)."),
    "ck_estacion_orden": ("numero_orden", "No puede ser negativo (0 = bienvenida)."),
    "ck_estacion_minutos": ("minuto_fin", "El minuto de inicio no puede ser negativo ni mayor que el de fin."),
    "ck_tarifa_valor": ("valor_cop", "No puede ser negativo."),
    "ck_tarifa_rango": ("visitantes_hasta", "Desde debe ser mayor que 0 y hasta mayor o igual a desde."),
    "ck_tarifa_vigencia": ("fecha_vigencia_hasta", "Debe ser igual o posterior al inicio de la vigencia."),
    "ck_recorrido_perfil_talento_cantidad": ("cantidad_personas", "Debe ser mayor que 0."),
    "ck_recorrido_entidad_emergencia_tiempo": ("tiempo_traslado_minutos", "No puede ser negativo."),
    "ck_diligenciamiento_declaracion": (
        "acepta_declaracion_veracidad",
        "Para aceptar la declaración indique firmante y fecha de declaración.",
    ),
    "ck_diligenciamiento_validacion": ("fecha_validacion", "Persona que valida y fecha de validación van juntas."),
    "uq_canal_contacto_principal": ("es_principal", "El prestador ya tiene un canal principal de este tipo."),
    "uq_momento_destacado_recorrido_orden": ("numero_orden", "Ya existe un momento con ese orden."),
    "uq_estacion_recorrido_orden": ("numero_orden", "Ya existe una estación con ese orden."),
    "uq_recorrido_lider_nombre": ("nombre_comercial", "El prestador ya tiene un recorrido con ese nombre."),
    "uq_tarifa_recorrido_tipo_rango_vigencia": ("visitantes_desde", "Ya existe esa tarifa para ese rango y vigencia."),
}

DUPLICADO, REFERENCIA, TRIGGER = "23505", "23503", "P0001"
# Datos inválidos: texto muy largo, número fuera de rango, formato de fecha o número incorrecto.
DATO_INVALIDO = {"22001", "22003", "22007", "22008", "22P02"}


def _respuesta(detalle, errores=None, estado=status.HTTP_400_BAD_REQUEST):
    return Response({"detail": detalle, "errores": errores}, status=estado)  # formato de errores de SIGOT


def traducir_error_bd(exc, context):
    """Devuelve la respuesta para un error de PostgreSQL o None si no es una regla conocida.
    La llama el manejador general de errores (apps/comun/exceptions.py)."""
    causa = exc.__cause__
    diag = getattr(causa, "diag", None)
    codigo = getattr(causa, "sqlstate", None) or ""
    restriccion = getattr(diag, "constraint_name", None)
    mensaje = getattr(diag, "message_primary", None) or str(exc)

    if restriccion in MENSAJES:
        campo, texto = MENSAJES[restriccion]
        respuesta = _respuesta(f"{campo.replace('_', ' ').capitalize()}: {texto}", {campo: [texto]})
    elif codigo == DUPLICADO:
        respuesta = _respuesta("Ya existe un registro con esos datos.")
    elif codigo == REFERENCIA and context["request"].method == "DELETE":
        respuesta = _respuesta(
            "No se puede eliminar: otros registros dependen de este.", estado=status.HTTP_409_CONFLICT
        )
    elif codigo == REFERENCIA:
        respuesta = _respuesta("Uno de los registros relacionados no existe.")
    elif codigo == TRIGGER or codigo.startswith("23") or codigo in DATO_INVALIDO:  # regla o dato inválido
        respuesta = _respuesta(mensaje)
    else:
        return None  # error inesperado: lo maneja el flujo normal (500)
    set_rollback()
    return respuesta
