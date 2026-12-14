from django.db.models import Q
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser

from apps.comun.permissions import PermisoPorRol, es_admin, operador_de

from .models import Actividad, Hotel, TarifaHotel
from .serializers import ActividadSerializer, HotelSerializer, TarifaHotelSerializer


class ServicioOperadorMixin:
    """Lectura pública de lo activo; cada operador gestiona solo lo suyo (?mios=true lista solo lo propio)."""

    permission_classes = [PermisoPorRol]
    permiso_escritura = "servicios.gestionar"
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def propietario_de(self, obj):
        return obj.operador

    def filtrar_por_usuario(self, consulta):
        usuario = self.request.user
        operador = operador_de(usuario)
        if self.request.query_params.get("mios") in ("1", "true", "True") and operador:
            return consulta.filter(operador=operador)
        if es_admin(usuario):
            return consulta
        if operador:
            return consulta.filter(Q(activo=True) | Q(operador=operador))
        return consulta.filter(activo=True)

    def perform_create(self, serializer):
        usuario = self.request.user
        if es_admin(usuario):
            serializer.save()
            return
        operador = operador_de(usuario)
        if operador is None:
            raise PermissionDenied("Registre primero los datos de su empresa.")
        serializer.save(operador=operador)


class HotelViewSet(ServicioOperadorMixin, viewsets.ModelViewSet):
    """Hoteles y alojamientos con sus tarifas."""

    serializer_class = HotelSerializer
    filterset_fields = ["destino", "estrellas", "activo", "operador"]
    search_fields = ["nombre", "destino__nombre", "destino__ciudad"]
    ordering_fields = ["nombre", "estrellas", "creado"]

    def get_queryset(self):
        consulta = Hotel.objects.select_related("destino", "operador").prefetch_related("tarifas")
        return self.filtrar_por_usuario(consulta)


class ActividadViewSet(ServicioOperadorMixin, viewsets.ModelViewSet):
    """Actividades turísticas: precio, horario, duración y cupo."""

    serializer_class = ActividadSerializer
    filterset_fields = ["destino", "tipo", "activo", "operador"]
    search_fields = ["nombre", "descripcion", "destino__nombre"]
    ordering_fields = ["nombre", "precio", "duracion_minutos", "creado"]

    def get_queryset(self):
        consulta = Actividad.objects.select_related("destino", "operador")
        return self.filtrar_por_usuario(consulta)


class TarifaHotelViewSet(viewsets.ModelViewSet):
    """Tarifas por tipo de habitación y temporada (filtre con ?hotel=<id>)."""

    serializer_class = TarifaHotelSerializer
    permission_classes = [PermisoPorRol]
    permiso_escritura = "servicios.gestionar"
    filterset_fields = ["hotel", "tipo_habitacion", "temporada", "disponible"]
    ordering_fields = ["precio_noche"]

    def propietario_de(self, obj):
        return obj.hotel.operador

    def get_queryset(self):
        return TarifaHotel.objects.select_related("hotel__operador")
