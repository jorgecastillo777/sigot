from django.contrib import admin

from .models import ConversacionChatbot, PreguntaFrecuente


@admin.register(PreguntaFrecuente)
class PreguntaFrecuenteAdmin(admin.ModelAdmin):
    list_display = ["pregunta", "categoria", "activa", "orden"]
    list_filter = ["activa", "categoria"]
    search_fields = ["pregunta", "palabras_clave"]


@admin.register(ConversacionChatbot)
class ConversacionAdmin(admin.ModelAdmin):
    list_display = ["mensaje", "intencion", "fecha"]
    list_filter = ["intencion"]
