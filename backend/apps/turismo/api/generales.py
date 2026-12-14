"""Indicadores del módulo de turismo para el panel de gestión."""

from django.db.models import Count
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from ..models import Diligenciamiento, PrestadorTuristico, Recorrido, Tarifa
from .base import EsGestor


@extend_schema(responses=None, summary="Indicadores del portafolio de turismo de naturaleza")
@api_view(["GET"])
@permission_classes([EsGestor])
def resumen(request):
    por_estado = Recorrido.objects.values("estado__codigo").annotate(total=Count("id")).order_by("estado__codigo")
    diligencias = Diligenciamiento.objects.values("estado__codigo").annotate(total=Count("id"))
    return Response(
        {
            "prestadores_activos": PrestadorTuristico.objects.filter(esta_activo=True).count(),
            "recorridos_por_estado": {f["estado__codigo"]: f["total"] for f in por_estado},
            "tarifas": Tarifa.objects.count(),
            "diligenciamientos_por_estado": {f["estado__codigo"]: f["total"] for f in diligencias},
        }
    )
