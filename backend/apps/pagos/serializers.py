from rest_framework import serializers

from .models import Pago


class PagoSerializer(serializers.ModelSerializer):
    reserva_codigo = serializers.CharField(source="reserva.codigo", read_only=True)
    reserva_estado = serializers.CharField(source="reserva.estado", read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)
    proveedor_display = serializers.CharField(source="get_proveedor_display", read_only=True)
    monto = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = Pago
        fields = [
            "id",
            "reserva",
            "reserva_codigo",
            "reserva_estado",
            "referencia",
            "monto",
            "moneda",
            "proveedor",
            "proveedor_display",
            "estado",
            "estado_display",
            "transaccion_id",
            "metodo_pago",
            "creado",
            "actualizado",
        ]


class IniciarPagoSerializer(serializers.Serializer):
    reserva = serializers.IntegerField()


class EventoWompiSerializer(serializers.Serializer):
    """Estructura del evento que Wompi envía al webhook."""

    event = serializers.CharField()
    data = serializers.DictField()
    signature = serializers.DictField()
    timestamp = serializers.IntegerField()
    environment = serializers.CharField(required=False)
