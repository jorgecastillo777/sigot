from rest_framework import serializers

from apps.comun.serializers import ImagenBaseSerializer
from apps.comun.utils import url_absoluta

from .models import Categoria, Destino, ImagenDestino


class CategoriaSerializer(serializers.ModelSerializer):
    total_destinos = serializers.SerializerMethodField()

    class Meta:
        model = Categoria
        fields = ["id", "nombre", "descripcion", "icono", "activa", "total_destinos"]

    def get_total_destinos(self, obj):
        return obj.destinos.filter(activo=True).count()


class ImagenDestinoSerializer(ImagenBaseSerializer):
    class Meta(ImagenBaseSerializer.Meta):
        model = ImagenDestino


def url_imagen_principal(request, objeto):
    imagen = objeto.imagen_principal
    return url_absoluta(request, imagen.imagen, imagen.url_externa) if imagen else None


class DestinoListSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source="categoria.nombre", read_only=True)
    imagen = serializers.SerializerMethodField()

    class Meta:
        model = Destino
        fields = [
            "id",
            "nombre",
            "slug",
            "categoria",
            "categoria_nombre",
            "descripcion_corta",
            "ciudad",
            "departamento",
            "pais",
            "imagen",
            "destacado",
            "activo",
        ]

    def get_imagen(self, obj):
        return url_imagen_principal(self.context.get("request"), obj)


class DestinoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source="categoria.nombre", read_only=True)
    imagenes = ImagenDestinoSerializer(many=True, read_only=True)
    imagen = serializers.SerializerMethodField()
    total_paquetes = serializers.SerializerMethodField()

    class Meta:
        model = Destino
        fields = [
            "id",
            "nombre",
            "slug",
            "categoria",
            "categoria_nombre",
            "descripcion_corta",
            "descripcion",
            "ciudad",
            "departamento",
            "pais",
            "latitud",
            "longitud",
            "clima",
            "mejor_epoca",
            "destacado",
            "activo",
            "imagen",
            "imagenes",
            "total_paquetes",
            "creado",
            "actualizado",
        ]
        read_only_fields = ["slug", "creado", "actualizado"]

    def get_imagen(self, obj):
        return url_imagen_principal(self.context.get("request"), obj)

    def get_total_paquetes(self, obj):
        from apps.paquetes.models import Paquete

        return obj.paquetes.filter(estado=Paquete.PUBLICADO, operador__aprobado=True).count()

    def validate_categoria(self, categoria):
        if not categoria.activa:
            raise serializers.ValidationError("La categoría seleccionada está inactiva.")
        return categoria

    def validate(self, attrs):
        latitud = attrs.get("latitud", getattr(self.instance, "latitud", None))
        longitud = attrs.get("longitud", getattr(self.instance, "longitud", None))
        if (latitud is None) != (longitud is None):
            raise serializers.ValidationError("Indique latitud y longitud juntas para ubicar el destino en el mapa.")
        return attrs
