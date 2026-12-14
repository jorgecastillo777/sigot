"""API de instrumentos y diligenciamientos (quién llenó, validó y firmó cada formulario). Privada."""

from drf_spectacular.utils import extend_schema
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .. import servicios
from ..models import Diligenciamiento, Instrumento, Persona
from .base import AdministraCatalogos, EsGestor


class InstrumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Instrumento
        fields = "__all__"


class InstrumentoViewSet(viewsets.ModelViewSet):
    queryset = Instrumento.objects.all()
    serializer_class = InstrumentoSerializer
    permission_classes = [EsGestor, AdministraCatalogos]
    pagination_class = None


class DiligenciamientoSerializer(serializers.ModelSerializer):
    instrumento_nombre = serializers.StringRelatedField(source="instrumento", read_only=True)
    prestador_nombre = serializers.StringRelatedField(source="prestador", read_only=True)
    recorrido_nombre = serializers.StringRelatedField(source="recorrido", read_only=True)
    estado_codigo = serializers.SlugRelatedField(source="estado", slug_field="codigo", read_only=True)
    estado_nombre = serializers.StringRelatedField(source="estado", read_only=True)

    class Meta:
        model = Diligenciamiento
        fields = "__all__"
        read_only_fields = ["persona_valida", "fecha_validacion"]  # se llenan con la acción "validar"

    def validate_estado(self, estado):
        if estado.codigo == "VALIDADO" and getattr(self.instance, "estado", None) != estado:
            raise serializers.ValidationError("Para validar use la acción «Validar» (registra quién y cuándo).")
        return estado

    def validate(self, datos):
        recorrido = datos.get("recorrido", getattr(self.instance, "recorrido", None))
        prestador = datos.get("prestador", getattr(self.instance, "prestador", None))
        if recorrido and prestador and recorrido.prestador_lider_id != prestador.id:
            raise serializers.ValidationError({"recorrido": ["El recorrido debe ser liderado por el prestador."]})
        return datos


class ValidacionSerializer(serializers.Serializer):
    persona_valida = serializers.PrimaryKeyRelatedField(queryset=Persona.objects.all())


class DiligenciamientoViewSet(viewsets.ModelViewSet):
    queryset = Diligenciamiento.objects.select_related("instrumento", "estado")
    serializer_class = DiligenciamientoSerializer
    permission_classes = [EsGestor]
    filterset_fields = ["instrumento", "prestador", "recorrido", "estado"]

    @extend_schema(
        request=ValidacionSerializer,
        responses=DiligenciamientoSerializer,
        summary="Valida el instrumento (queda VALIDADO con la fecha de hoy)",
    )
    @action(detail=True, methods=["post"])
    def validar(self, request, pk=None):
        entrada = ValidacionSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        diligenciamiento = servicios.validar_diligenciamiento(
            self.get_object(), entrada.validated_data["persona_valida"]
        )
        return Response(DiligenciamientoSerializer(diligenciamiento).data)
