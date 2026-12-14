from rest_framework import serializers

from .models import ConversacionChatbot, PreguntaFrecuente


class PreguntaFrecuenteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PreguntaFrecuente
        fields = ["id", "pregunta", "respuesta", "palabras_clave", "categoria", "activa", "orden", "creado"]
        read_only_fields = ["creado"]


class MensajeSerializer(serializers.Serializer):
    mensaje = serializers.CharField(max_length=500, allow_blank=True)
    sesion = serializers.CharField(max_length=64, required=False, allow_blank=True, default="")


class ConversacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConversacionChatbot
        fields = ["id", "sesion", "mensaje", "intencion", "respuesta", "fecha"]
