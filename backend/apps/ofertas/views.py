from django.db.models import Q
from django.utils import timezone
from django_filters import rest_framework as filtros
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.comun.permissions import PermisoPorRol, es_admin, operador_de

from .models import Oferta
from .serializers import OfertaSerializer


class OfertaFilter(filtros.FilterSet):
    estado = filtros.ChoiceFilter(
        method="filtrar_estado",
        choices=[
            ("VIGENTE", "Vigentes"),
            ("PROGRAMADA", "Programadas"),
            ("VENCIDA", "Vencidas"),
            ("INACTIVA", "Inactivas"),
        ],
    )
    paquete = filtros.NumberFilter(field_name="paquetes__id", distinct=True)

    class Meta:
        model = Oferta
        fields = ["estado", "paquete", "destacada", "tipo_descuento", "operador"]

    def filtrar_estado(self, consulta, nombre, valor):
        hoy = timezone.localdate()
        if valor == "INACTIVA":
            return consulta.filter(activa=False)
        if valor == "PROGRAMADA":
            return consulta.filter(activa=True, fecha_inicio__gt=hoy)
        if valor == "VENCIDA":
            return consulta.filter(activa=True, fecha_fin__lt=hoy)
        return consulta.vigentes()


class OfertaViewSet(viewsets.ModelViewSet):
    """Ofertas y promociones. El público ve las vigentes; operadores y administrador las gestionan."""

    serializer_class = OfertaSerializer
    permission_classes = [PermisoPorRol]
    permiso_escritura = "ofertas.gestionar"
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    filterset_class = OfertaFilter
    search_fields = ["titulo", "descripcion"]
    ordering_fields = ["fecha_inicio", "fecha_fin", "valor"]

    def propietario_de(self, obj):
        return obj.operador

    def get_queryset(self):
        consulta = Oferta.objects.select_related("operador").prefetch_related("paquetes__operador")
        usuario = self.request.user
        operador = operador_de(usuario)
        publicas = Q(activa=True, fecha_inicio__lte=timezone.localdate(), fecha_fin__gte=timezone.localdate())
        if self.request.query_params.get("mios") in ("1", "true", "True") and operador:
            return consulta.filter(operador=operador)
        if es_admin(usuario):
            return consulta
        if operador:
            return consulta.filter(publicas | Q(operador=operador)).distinct()
        return consulta.filter(publicas)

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
    def vigentes(self, request):
        """Ofertas vigentes hoy (las destacadas primero), para la página de inicio."""
        consulta = Oferta.objects.vigentes().prefetch_related("paquetes__operador").order_by("-destacada", "fecha_fin")
        return Response(self.get_serializer(consulta[:12], many=True).data)
