from django_filters import rest_framework as filtros
from rest_framework import viewsets

from apps.comun.mixins import GaleriaImagenesMixin
from apps.comun.permissions import PermisoPorRol, es_admin

from .models import Categoria, Destino
from .serializers import CategoriaSerializer, DestinoListSerializer, DestinoSerializer, ImagenDestinoSerializer


class CategoriaViewSet(viewsets.ModelViewSet):
    """Categorías de destinos (playa, montaña, cultural...). Lectura pública; gestión del administrador."""

    serializer_class = CategoriaSerializer
    permission_classes = [PermisoPorRol]
    permiso_escritura = "destinos.gestionar"
    search_fields = ["nombre"]
    filterset_fields = ["activa"]
    pagination_class = None

    def get_queryset(self):
        if es_admin(self.request.user):
            return Categoria.objects.all()
        return Categoria.objects.filter(activa=True)


class DestinoFilter(filtros.FilterSet):
    departamento = filtros.CharFilter(lookup_expr="iexact")
    ciudad = filtros.CharFilter(lookup_expr="iexact")

    class Meta:
        model = Destino
        fields = ["categoria", "departamento", "ciudad", "destacado", "activo"]


class DestinoViewSet(GaleriaImagenesMixin, viewsets.ModelViewSet):
    """Destinos turísticos con galería de imágenes y ubicación. El administrador los gestiona."""

    permission_classes = [PermisoPorRol]
    permiso_escritura = "destinos.gestionar"
    filterset_class = DestinoFilter
    search_fields = ["nombre", "ciudad", "departamento", "descripcion_corta"]
    ordering_fields = ["nombre", "creado", "departamento"]
    imagen_serializer_class = ImagenDestinoSerializer
    imagen_campo_padre = "destino"

    def get_queryset(self):
        consulta = Destino.objects.select_related("categoria").prefetch_related("imagenes")
        if es_admin(self.request.user):
            return consulta
        return consulta.filter(activo=True)

    def get_serializer_class(self):
        return DestinoListSerializer if self.action == "list" else DestinoSerializer
