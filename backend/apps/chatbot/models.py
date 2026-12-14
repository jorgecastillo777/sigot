from django.conf import settings
from django.db import models

from apps.comun.models import ModeloBase


class PreguntaFrecuente(ModeloBase):
    pregunta = models.CharField(max_length=200)
    respuesta = models.TextField()
    palabras_clave = models.CharField(
        max_length=300, help_text="Separadas por coma. Ej: cancelar, cancelación, devolución"
    )
    categoria = models.CharField(max_length=60, blank=True)
    activa = models.BooleanField(default=True)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = "pregunta frecuente"
        verbose_name_plural = "preguntas frecuentes"
        ordering = ["orden", "pregunta"]

    def __str__(self):
        return self.pregunta


class ConversacionChatbot(models.Model):
    """Registro de mensajes para conocer qué preguntan los visitantes."""

    sesion = models.CharField(max_length=64, blank=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    mensaje = models.CharField(max_length=500)
    intencion = models.CharField(max_length=30)
    respuesta = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "mensaje del chatbot"
        verbose_name_plural = "mensajes del chatbot"
        ordering = ["-fecha"]
