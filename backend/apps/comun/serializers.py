from rest_framework import serializers

from .utils import url_absoluta
from .validators import VALIDADORES_IMAGEN


class ImagenBaseSerializer(serializers.ModelSerializer):
    """Serializador para galerías: acepta un archivo (multipart) o una URL externa."""

    imagen = serializers.ImageField(write_only=True, required=False, validators=VALIDADORES_IMAGEN)
    url = serializers.SerializerMethodField()

    class Meta:
        fields = ["id", "imagen", "url_externa", "url", "descripcion", "es_principal", "orden"]

    def get_url(self, obj):
        return url_absoluta(self.context.get("request"), obj.imagen, obj.url_externa)

    def validate(self, attrs):
        if not attrs.get("imagen") and not attrs.get("url_externa"):
            raise serializers.ValidationError("Debe subir una imagen o indicar una URL externa.")
        return attrs
