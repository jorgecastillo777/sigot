from django.db.models import Prefetch, Q
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.comun.mixins import GaleriaImagenesMixin
from apps.comun.permissions import PermisoPorRol, es_admin, operador_de
from apps.ofertas.models import Oferta

from .filters import PaqueteFilter
from .models import Paquete, SalidaPaquete
from .serializers import (
    ImagenPaqueteSerializer,
    PaqueteDetailSerializer,
    PaqueteListSerializer,
    PaqueteWriteSerializer,
    SalidaSerializer,
)

PUBLICADOS = Q(estado=Paquete.PUBLICADO, operador__aprobado=True)


def es_verdadero(valor):
    return valor in ("1", "true", "True")


class PaqueteViewSet(GaleriaImagenesMixin, viewsets.ModelViewSet):
    """
    Paquetes turísticos. Los visitantes ven los publicados; cada operador gestiona los suyos
    (use ?mios=true para listar solo los propios, en cualquier estado).
    """

    permission_classes = [PermisoPorRol]
    permiso_escritura = "paquetes.gestionar"
    filterset_class = PaqueteFilter
    search_fields = ["nombre", "descripcion_corta", "destinos__nombre", "destinos__ciudad"]
    ordering_fields = ["precio_persona", "duracion_dias", "creado", "nombre"]
    imagen_serializer_class = ImagenPaqueteSerializer
    imagen_campo_padre = "paquete"

    def propietario_de(self, obj):
        return obj.operador

    def get_serializer_class(self):
        if self.action == "list" or self.action == "destacados":
            return PaqueteListSerializer
        if self.action in ("create", "update", "partial_update"):
            return PaqueteWriteSerializer
        return PaqueteDetailSerializer

    def get_queryset(self):
        hoy = timezone.localdate()
        consulta = Paquete.objects.select_related("operador").prefetch_related(
            "destinos",
            "imagenes",
            Prefetch("ofertas", queryset=Oferta.objects.vigentes(), to_attr="ofertas_vigentes_cache"),
            Prefetch(
                "salidas",
                queryset=SalidaPaquete.objects.filter(activa=True, fecha_salida__gt=hoy).order_by("fecha_salida"),
                to_attr="salidas_futuras_cache",
            ),
        )
        if self.action not in ("list", "destacados"):
            consulta = consulta.prefetch_related(
                "paquete_hoteles__hotel__destino",
                "actividades",
                "seguros",
                "itinerario__dias__items__actividad",
                "itinerario__dias__items__destino",
                "itinerario__dias__hotel",
            )
        usuario = self.request.user
        operador = operador_de(usuario)
        if es_verdadero(self.request.query_params.get("mios")) and operador:
            return consulta.filter(operador=operador)
        if es_admin(usuario):
            return consulta
        if operador:
            return consulta.filter(PUBLICADOS | Q(operador=operador))
        return consulta.filter(PUBLICADOS)

    def perform_create(self, serializer):
        usuario = self.request.user
        if es_admin(usuario):
            serializer.save()
            return
        operador = operador_de(usuario)
        if operador is None:
            raise PermissionDenied("Registre primero los datos de su empresa.")
        serializer.save(operador=operador)

    @action(detail=False, methods=["get"])
    def destacados(self, request):
        """Paquetes destacados publicados (máximo 8) para la página de inicio."""
        consulta = self.get_queryset().filter(PUBLICADOS, destacado=True)[:8]
        return Response(self.get_serializer(consulta, many=True).data)

    @action(detail=True, methods=["get"])
    def disponibilidad(self, request, pk=None):
        """Salidas futuras con cupos del paquete."""
        paquete = self.get_object()
        return Response(SalidaSerializer(paquete.salidas_futuras(), many=True, context={"request": request}).data)


class SalidaViewSet(viewsets.ModelViewSet):
    """Fechas de salida y cupos de cada paquete (filtre con ?paquete=<id>)."""

    serializer_class = SalidaSerializer
    permission_classes = [PermisoPorRol]
    permiso_escritura = "paquetes.gestionar"
    filterset_fields = ["paquete", "activa"]
    ordering_fields = ["fecha_salida"]

    def propietario_de(self, obj):
        return obj.paquete.operador

    def get_queryset(self):
        consulta = SalidaPaquete.objects.select_related("paquete__operador")
        usuario = self.request.user
        operador = operador_de(usuario)
        if es_admin(usuario):
            return consulta
        visibles = Q(paquete__estado=Paquete.PUBLICADO, paquete__operador__aprobado=True)
        if operador:
            return consulta.filter(visibles | Q(paquete__operador=operador))
        return consulta.filter(visibles, activa=True)
