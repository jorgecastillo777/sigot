from rest_framework import serializers

from .models import Seguro


class SeguroSerializer(serializers.ModelSerializer):
    tipo_cobro_display = serializers.CharField(source="get_tipo_cobro_display", read_only=True)
    total_paquetes = serializers.SerializerMethodField()

    class Meta:
        model = Seguro
        fields = [
            "id",
            "nombre",
            "aseguradora",
            "descripcion",
            "cobertura",
            "tipo_cobro",
            "tipo_cobro_display",
            "costo",
            "valor_asegurado",
            "activo",
            "total_paquetes",
            "creado",
        ]
        read_only_fields = ["creado"]

    def get_total_paquetes(self, obj):
        return obj.paquetes.count()


class SeguroResumenSerializer(serializers.ModelSerializer):
    tipo_cobro_display = serializers.CharField(source="get_tipo_cobro_display", read_only=True)

    class Meta:
        model = Seguro
        fields = [
            "id",
            "nombre",
            "aseguradora",
            "cobertura",
            "tipo_cobro",
            "tipo_cobro_display",
            "costo",
            "valor_asegurado",
        ]
