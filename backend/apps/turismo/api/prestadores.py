"""API de personas y prestadores turísticos (formulario de portafolio FRM-POR-MV-02)."""

from rest_framework import serializers, viewsets

from ..models import (
    BancoFotografico,
    CanalContacto,
    OfertaComplementaria,
    Persona,
    PrestadorRespaldo,
    PrestadorTuristico,
)
from .base import VisibilidadMixin, es_gestor, relacion


class PersonaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Persona
        fields = "__all__"


class PersonaViewSet(VisibilidadMixin, viewsets.ModelViewSet):
    """Datos personales: privados (solo gestores)."""

    queryset = Persona.objects.all()
    serializer_class = PersonaSerializer
    filtro_publico = None
    search_fields = ["nombre_completo", "numero_documento"]


class CanalContactoSerializer(serializers.ModelSerializer):
    tipo_nombre = serializers.StringRelatedField(source="tipo", read_only=True)
    prestador_nombre = serializers.StringRelatedField(source="prestador", read_only=True)

    class Meta:
        model = CanalContacto
        fields = "__all__"


class CanalContactoViewSet(VisibilidadMixin, viewsets.ModelViewSet):
    queryset = CanalContacto.objects.select_related("tipo")
    serializer_class = CanalContactoSerializer
    filtro_publico = {"prestador__esta_activo": True}
    filterset_fields = ["prestador", "tipo", "es_principal"]


class PrestadorSerializer(serializers.ModelSerializer):
    municipio_nombre = serializers.StringRelatedField(source="municipio", read_only=True)
    canales = CanalContactoSerializer(many=True, read_only=True)

    class Meta:
        model = PrestadorTuristico
        fields = "__all__"

    def validate(self, datos):
        # Mismo control que el trigger de la BD, pero con el error sobre el campo exacto.
        municipio = datos.get("municipio", getattr(self.instance, "municipio", None))
        corregimiento = datos.get("corregimiento", getattr(self.instance, "corregimiento", None))
        vereda = datos.get("vereda", getattr(self.instance, "vereda", None))
        if corregimiento and corregimiento.municipio_id != municipio.id:
            raise serializers.ValidationError({"corregimiento": ["No pertenece al municipio indicado."]})
        if vereda and (
            vereda.municipio_id != municipio.id
            or (corregimiento and vereda.corregimiento_id not in (None, corregimiento.id))
        ):
            raise serializers.ValidationError({"vereda": ["No pertenece al municipio o corregimiento indicado."]})
        return datos


class PrestadorViewSet(VisibilidadMixin, viewsets.ModelViewSet):
    """Visitantes: solo prestadores activos y sin el representante (dato personal)."""

    queryset = PrestadorTuristico.objects.select_related("municipio").prefetch_related("canales__tipo")
    serializer_class = PrestadorSerializer
    filtro_publico = {"esta_activo": True}
    filterset_fields = ["municipio", "esta_activo"]
    search_fields = ["nombre_comercial", "numero_registro"]
    ordering_fields = ["nombre_comercial", "creado_en"]

    def get_serializer(self, *args, **kwargs):
        serializer = super().get_serializer(*args, **kwargs)
        if not es_gestor(self.request.user):
            campos = serializer.child.fields if hasattr(serializer, "child") else serializer.fields
            campos.pop("representante", None)
        return serializer


# Tablas de llave compuesta del prestador: .../prestadores/<id>/<ruta>/<id_elemento>/
PRESTADOR_RELACIONES = {
    "respaldos": relacion(
        PrestadorRespaldo,
        "tipo",
        ["identificador", "entidad_emisora", "fecha_vencimiento"],
        padre="prestador",
        publico=False,
    ),
    "ofertas-complementarias": relacion(OfertaComplementaria, "servicio", ["detalle"], padre="prestador"),
    "banco-fotografico": relacion(BancoFotografico, "tipo_foto", ["cantidad_fotos"], padre="prestador", publico=False),
}
