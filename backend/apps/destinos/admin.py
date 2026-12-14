from django.contrib import admin

from .models import Categoria, Destino, ImagenDestino


class ImagenDestinoInline(admin.TabularInline):
    model = ImagenDestino
    extra = 0


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["nombre", "activa"]


@admin.register(Destino)
class DestinoAdmin(admin.ModelAdmin):
    list_display = ["nombre", "categoria", "ciudad", "departamento", "destacado", "activo"]
    list_filter = ["categoria", "departamento", "destacado", "activo"]
    search_fields = ["nombre", "ciudad", "departamento"]
    inlines = [ImagenDestinoInline]
