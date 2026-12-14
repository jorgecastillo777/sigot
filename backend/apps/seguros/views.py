from rest_framework import viewsets

from apps.comun.permissions import PermisoPorRol, es_admin

from .models import Seguro
from .serializers import SeguroSerializer


class SeguroViewSet(viewsets.ModelViewSet):
    """Seguros de viajero. Lectura pública de los activos; gestión del administrador."""

    serializer_class = SeguroSerializer
    permission_classes = [PermisoPorRol]
    permiso_escritura = "seguros.gestionar"
    filterset_fields = ["activo", "tipo_cobro", "paquetes"]
    search_fields = ["nombre", "aseguradora", "cobertura"]
    ordering_fields = ["costo", "nombre"]

    def get_queryset(self):
        if es_admin(self.request.user):
            return Seguro.objects.all()
        return Seguro.objects.filter(activo=True)
