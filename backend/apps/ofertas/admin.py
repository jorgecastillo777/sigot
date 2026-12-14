from django.contrib import admin

from .models import Oferta


@admin.register(Oferta)
class OfertaAdmin(admin.ModelAdmin):
    list_display = ["titulo", "tipo_descuento", "valor", "fecha_inicio", "fecha_fin", "activa", "destacada"]
    list_filter = ["activa", "destacada", "tipo_descuento"]
    filter_horizontal = ["paquetes"]
