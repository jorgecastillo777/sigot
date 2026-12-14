from rest_framework import serializers

from apps.comun.mixins import PropietarioSerializerMixin
from apps.comun.permissions import es_admin, operador_de
from apps.comun.utils import url_absoluta
from apps.comun.validators import VALIDADORES_IMAGEN

from .models import Actividad, Hotel, TarifaHotel


def validar_uso_por_operador(request, objeto, mensaje):
    """Un operador solo puede usar servicios propios o generales (sin operador)."""
    if request is None or es_admin(request.user) or objeto is None:
        return
    if objeto.operador_id is not None and objeto.operador != operador_de(request.user):
        raise serializers.ValidationError(mensaje)


class TarifaHotelSerializer(serializers.ModelSerializer):
    tipo_habitacion_display = serializers.CharField(source="get_tipo_habitacion_display", read_only=True)
    temporada_display = serializers.CharField(source="get_temporada_display", read_only=True)

    class Meta:
        model = TarifaHotel
        fields = [
            "id",
            "hotel",
            "tipo_habitacion",
            "tipo_habitacion_display",
            "temporada",
            "temporada_display",
            "capacidad",
            "precio_noche",
            "habitaciones_disponibles",
            "disponible",
        ]

    def validate_hotel(self, hotel):
        request = self.context.get("request")
        if request and not es_admin(request.user) and hotel.operador != operador_de(request.user):
            raise serializers.ValidationError("Solo puede administrar tarifas de sus propios hoteles.")
        return hotel


class HotelSerializer(PropietarioSerializerMixin, serializers.ModelSerializer):
    imagen = serializers.ImageField(write_only=True, required=False, allow_null=True, validators=VALIDADORES_IMAGEN)
    imagen_url = serializers.SerializerMethodField()
    destino_nombre = serializers.CharField(source="destino.nombre", read_only=True)
    operador_nombre = serializers.CharField(source="operador.razon_social", read_only=True, default=None)
    tarifas = TarifaHotelSerializer(many=True, read_only=True)
    precio_desde = serializers.SerializerMethodField()

    class Meta:
        model = Hotel
        fields = [
            "id",
            "nombre",
            "destino",
            "destino_nombre",
            "operador",
            "operador_nombre",
            "descripcion",
            "estrellas",
            "direccion",
            "telefono",
            "email",
            "comodidades",
            "imagen",
            "imagen_externa",
            "imagen_url",
            "activo",
            "tarifas",
            "precio_desde",
            "creado",
        ]
        read_only_fields = ["creado"]
        extra_kwargs = {"operador": {"required": False}}

    def get_imagen_url(self, obj):
        return url_absoluta(self.context.get("request"), obj.imagen, obj.imagen_externa)

    def get_precio_desde(self, obj):
        precios = [t.precio_noche for t in obj.tarifas.all() if t.disponible]
        return min(precios) if precios else None


class ActividadSerializer(PropietarioSerializerMixin, serializers.ModelSerializer):
    imagen = serializers.ImageField(write_only=True, required=False, allow_null=True, validators=VALIDADORES_IMAGEN)
    imagen_url = serializers.SerializerMethodField()
    destino_nombre = serializers.CharField(source="destino.nombre", read_only=True)
    operador_nombre = serializers.CharField(source="operador.razon_social", read_only=True, default=None)
    tipo_display = serializers.CharField(source="get_tipo_display", read_only=True)

    class Meta:
        model = Actividad
        fields = [
            "id",
            "nombre",
            "destino",
            "destino_nombre",
            "operador",
            "operador_nombre",
            "tipo",
            "tipo_display",
            "descripcion",
            "precio",
            "duracion_minutos",
            "hora_inicio",
            "horario",
            "cupo_maximo",
            "incluye",
            "imagen",
            "imagen_externa",
            "imagen_url",
            "activo",
            "creado",
        ]
        read_only_fields = ["creado"]
        extra_kwargs = {"operador": {"required": False}}

    def get_imagen_url(self, obj):
        return url_absoluta(self.context.get("request"), obj.imagen, obj.imagen_externa)


class HotelResumenSerializer(serializers.ModelSerializer):
    imagen_url = serializers.SerializerMethodField()
    destino_nombre = serializers.CharField(source="destino.nombre", read_only=True)

    class Meta:
        model = Hotel
        fields = ["id", "nombre", "estrellas", "destino", "destino_nombre", "direccion", "comodidades", "imagen_url"]

    def get_imagen_url(self, obj):
        return url_absoluta(self.context.get("request"), obj.imagen, obj.imagen_externa)


class ActividadResumenSerializer(serializers.ModelSerializer):
    imagen_url = serializers.SerializerMethodField()
    tipo_display = serializers.CharField(source="get_tipo_display", read_only=True)

    class Meta:
        model = Actividad
        fields = ["id", "nombre", "tipo", "tipo_display", "descripcion", "precio", "duracion_minutos", "imagen_url"]

    def get_imagen_url(self, obj):
        return url_absoluta(self.context.get("request"), obj.imagen, obj.imagen_externa)
