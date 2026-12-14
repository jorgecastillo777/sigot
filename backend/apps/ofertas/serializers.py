from rest_framework import serializers

from apps.comun.mixins import PropietarioSerializerMixin
from apps.comun.permissions import es_admin, operador_de
from apps.comun.utils import url_absoluta
from apps.comun.validators import VALIDADORES_IMAGEN
from apps.paquetes.models import Paquete

from .models import Oferta


class PaqueteMiniSerializer(serializers.ModelSerializer):
    precio_final = serializers.SerializerMethodField()

    class Meta:
        model = Paquete
        fields = ["id", "nombre", "precio_persona", "precio_final", "duracion_dias"]

    def get_precio_final(self, obj):
        oferta = self.context.get("oferta")
        if oferta is not None and oferta.estado == "VIGENTE":
            return obj.precio_persona - oferta.descuento_para(obj.precio_persona)
        return obj.precio_final()


class OfertaSerializer(PropietarioSerializerMixin, serializers.ModelSerializer):
    imagen = serializers.ImageField(write_only=True, required=False, allow_null=True, validators=VALIDADORES_IMAGEN)
    imagen_url = serializers.SerializerMethodField()
    paquetes = serializers.PrimaryKeyRelatedField(many=True, queryset=Paquete.objects.all())
    paquetes_detalle = serializers.SerializerMethodField()
    etiqueta = serializers.CharField(read_only=True)
    estado = serializers.CharField(read_only=True)
    operador_nombre = serializers.CharField(source="operador.razon_social", read_only=True, default=None)

    class Meta:
        model = Oferta
        fields = [
            "id",
            "operador",
            "operador_nombre",
            "titulo",
            "descripcion",
            "tipo_descuento",
            "valor",
            "etiqueta",
            "fecha_inicio",
            "fecha_fin",
            "estado",
            "paquetes",
            "paquetes_detalle",
            "destacada",
            "activa",
            "imagen",
            "imagen_externa",
            "imagen_url",
            "creado",
        ]
        read_only_fields = ["creado"]
        extra_kwargs = {"operador": {"required": False}}

    def get_imagen_url(self, obj):
        return url_absoluta(self.context.get("request"), obj.imagen, obj.imagen_externa)

    def get_paquetes_detalle(self, obj):
        contexto = {**self.context, "oferta": obj}
        return PaqueteMiniSerializer(obj.paquetes.all(), many=True, context=contexto).data

    def validate_paquetes(self, paquetes):
        if not paquetes:
            raise serializers.ValidationError("Seleccione al menos un paquete.")
        request = self.context.get("request")
        if request and not es_admin(request.user):
            operador = operador_de(request.user)
            ajenos = [p.nombre for p in paquetes if p.operador != operador]
            if ajenos:
                raise serializers.ValidationError(f"Solo puede aplicar ofertas a sus paquetes: {', '.join(ajenos)}.")
        return paquetes

    def validate(self, attrs):
        attrs = super().validate(attrs)
        inicio = attrs.get("fecha_inicio", getattr(self.instance, "fecha_inicio", None))
        fin = attrs.get("fecha_fin", getattr(self.instance, "fecha_fin", None))
        if inicio and fin and fin < inicio:
            raise serializers.ValidationError(
                {"fecha_fin": "La fecha de finalización debe ser igual o posterior a la de inicio."}
            )
        tipo = attrs.get("tipo_descuento", getattr(self.instance, "tipo_descuento", Oferta.PORCENTAJE))
        valor = attrs.get("valor", getattr(self.instance, "valor", None))
        if tipo == Oferta.PORCENTAJE and valor is not None and valor > 100:
            raise serializers.ValidationError({"valor": "El porcentaje de descuento no puede superar 100."})
        request = self.context.get("request")
        if request and not es_admin(request.user):
            attrs.pop("destacada", None)
        return attrs
