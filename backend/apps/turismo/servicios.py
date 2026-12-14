"""Reglas de negocio que van más allá de una tabla: cotizar, publicar y validar."""

from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import (
    Diligenciamiento,
    EstadoDiligenciamiento,
    EstadoRecorrido,
    Recorrido,
    RecorridoCaracterizacion,
    RecorridoCondicionComercial,
    RecorridoUbicacion,
    Tarifa,
)

PESO = Decimal("1")


@dataclass
class Cotizacion:
    recorrido: str
    tipo_tarifa: str
    visitantes: int
    valor_por_persona: Decimal
    total: Decimal
    porcentaje_anticipo: Decimal
    anticipo: Decimal
    id_tarifa: int


def cotizar(recorrido: Recorrido, visitantes: int, tipo: str = "PUBLICO_POR_PERSONA", fecha: date | None = None):
    """Busca la tarifa vigente del rango que corresponde al grupo y calcula total y anticipo."""
    fecha = fecha or timezone.localdate()
    if visitantes < 1:
        raise ValidationError({"visitantes": ["Debe ser al menos 1."]})

    carac = RecorridoCaracterizacion.objects.filter(recorrido=recorrido).first()
    if carac and carac.cantidad_minima_visitantes and visitantes < carac.cantidad_minima_visitantes:
        raise ValidationError({"visitantes": [f"El grupo mínimo es de {carac.cantidad_minima_visitantes}."]})
    if carac and carac.cantidad_maxima_visitantes and visitantes > carac.cantidad_maxima_visitantes:
        raise ValidationError({"visitantes": [f"El grupo máximo es de {carac.cantidad_maxima_visitantes}."]})

    tarifa = (
        Tarifa.objects.filter(recorrido=recorrido, tipo__codigo=tipo, fecha_vigencia_desde__lte=fecha)
        .filter(Q(fecha_vigencia_hasta__isnull=True) | Q(fecha_vigencia_hasta__gte=fecha))
        .filter(Q(visitantes_desde__isnull=True) | Q(visitantes_desde__lte=visitantes))
        .filter(Q(visitantes_hasta__isnull=True) | Q(visitantes_hasta__gte=visitantes))
        .order_by("valor_cop")
        .first()
    )
    if tarifa is None:
        raise ValidationError({"visitantes": [f"No hay una tarifa {tipo} vigente para {visitantes} visitantes."]})

    condicion = RecorridoCondicionComercial.objects.filter(recorrido=recorrido).first()
    porcentaje = (condicion.porcentaje_anticipo if condicion else None) or Decimal("0")
    total = tarifa.valor_cop * visitantes
    return Cotizacion(
        recorrido=recorrido.nombre_comercial,
        tipo_tarifa=tipo,
        visitantes=visitantes,
        valor_por_persona=tarifa.valor_cop,
        total=total,
        porcentaje_anticipo=porcentaje,
        anticipo=(total * porcentaje / 100).quantize(PESO, ROUND_HALF_UP),
        id_tarifa=tarifa.id,
    )


def faltantes_para_publicar(recorrido: Recorrido) -> list[str]:
    """Lo mínimo que debe tener la ficha técnica para mostrarse a los visitantes."""
    requisitos = {
        "ubicación": RecorridoUbicacion.objects.filter(recorrido=recorrido).exists(),
        "caracterización": RecorridoCaracterizacion.objects.filter(recorrido=recorrido).exists(),
        "condición comercial": RecorridoCondicionComercial.objects.filter(recorrido=recorrido).exists(),
        "al menos una tarifa": recorrido.tarifas.exists(),
        "al menos una estación del guion": recorrido.estaciones.exists(),
    }
    return [nombre for nombre, cumple in requisitos.items() if not cumple]


def cambiar_estado(recorrido: Recorrido, codigo: str) -> Recorrido:
    estado = EstadoRecorrido.objects.filter(codigo=codigo, esta_activo=True).first()
    if estado is None:
        raise ValidationError({"estado": [f"Estado '{codigo}' no existe."]})
    if codigo == "PUBLICADO":
        faltan = faltantes_para_publicar(recorrido)
        if faltan:
            raise ValidationError({"estado": [f"Para publicar falta: {', '.join(faltan)}."]})
    recorrido.estado = estado
    recorrido.save(update_fields=["estado"])
    return recorrido


@transaction.atomic
def validar_diligenciamiento(diligenciamiento: Diligenciamiento, persona_valida) -> Diligenciamiento:
    """Un tercero valida el instrumento: queda en estado VALIDADO con fecha de hoy."""
    if not diligenciamiento.acepta_declaracion_veracidad:
        raise ValidationError({"acepta_declaracion_veracidad": ["El prestador aún no acepta la declaración."]})
    if persona_valida.pk == diligenciamiento.persona_elabora_id:
        raise ValidationError({"persona_valida": ["Quien valida debe ser distinto de quien elaboró."]})
    diligenciamiento.estado = EstadoDiligenciamiento.objects.get(codigo="VALIDADO")
    diligenciamiento.persona_valida = persona_valida
    diligenciamiento.fecha_validacion = timezone.localdate()
    diligenciamiento.save(update_fields=["estado", "persona_valida", "fecha_validacion"])
    return diligenciamiento
