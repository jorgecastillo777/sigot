"""API de catálogos (24), división territorial y entidades de emergencia."""

from rest_framework import serializers, viewsets

from ..models import CATALOGOS, Corregimiento, Departamento, EntidadEmergencia, Municipio, Vereda
from .base import AdministraCatalogos, LecturaPublica


def catalogo_viewset(modelo):
    """Vista CRUD de un catálogo: lectura pública, edición solo administradores."""

    class Meta:
        model = modelo
        fields = "__all__"

    extra = (
        {"categoria_nombre": serializers.StringRelatedField(source="categoria", read_only=True)}
        if hasattr(modelo, "categoria")
        else {}
    )
    Serializador = type(f"{modelo.__name__}Serializer", (serializers.ModelSerializer,), {**extra, "Meta": Meta})
    filtros = ["esta_activo", "categoria"] if hasattr(modelo, "categoria") else ["esta_activo"]
    return type(
        f"{modelo.__name__}ViewSet",
        (viewsets.ModelViewSet,),
        {
            "queryset": modelo.objects.all(),
            "serializer_class": Serializador,
            "permission_classes": [AdministraCatalogos],
            "filterset_fields": filtros,
            "search_fields": ["codigo", "nombre"],
            "pagination_class": None,
        },
    )


CATALOGO_VIEWSETS = {ruta: catalogo_viewset(modelo) for ruta, modelo in CATALOGOS.items()}


# ---------- División territorial ----------
class DepartamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Departamento
        fields = "__all__"


class MunicipioSerializer(serializers.ModelSerializer):
    departamento_nombre = serializers.StringRelatedField(source="departamento", read_only=True)

    class Meta:
        model = Municipio
        fields = "__all__"


class CorregimientoSerializer(serializers.ModelSerializer):
    municipio_nombre = serializers.StringRelatedField(source="municipio", read_only=True)

    class Meta:
        model = Corregimiento
        fields = "__all__"


class VeredaSerializer(serializers.ModelSerializer):
    municipio_nombre = serializers.StringRelatedField(source="municipio", read_only=True)
    corregimiento_nombre = serializers.StringRelatedField(source="corregimiento", read_only=True)

    class Meta:
        model = Vereda
        fields = "__all__"


class TerritorioViewSet(viewsets.ModelViewSet):
    permission_classes = [AdministraCatalogos]
    search_fields = ["nombre"]
    pagination_class = None


class DepartamentoViewSet(TerritorioViewSet):
    queryset = Departamento.objects.all()
    serializer_class = DepartamentoSerializer


class MunicipioViewSet(TerritorioViewSet):
    queryset = Municipio.objects.all()
    serializer_class = MunicipioSerializer
    filterset_fields = ["departamento"]


class CorregimientoViewSet(TerritorioViewSet):
    queryset = Corregimiento.objects.all()
    serializer_class = CorregimientoSerializer
    filterset_fields = ["municipio"]


class VeredaViewSet(TerritorioViewSet):
    queryset = Vereda.objects.all()
    serializer_class = VeredaSerializer
    filterset_fields = ["municipio", "corregimiento"]


# ---------- Entidades de emergencia (directorio público) ----------
class EntidadEmergenciaSerializer(serializers.ModelSerializer):
    tipo_nombre = serializers.StringRelatedField(source="tipo", read_only=True)

    class Meta:
        model = EntidadEmergencia
        fields = "__all__"


class EntidadEmergenciaViewSet(viewsets.ModelViewSet):
    queryset = EntidadEmergencia.objects.select_related("tipo")
    serializer_class = EntidadEmergenciaSerializer
    permission_classes = [LecturaPublica]
    filterset_fields = ["tipo", "municipio"]
    search_fields = ["nombre"]
