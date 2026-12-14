from django.contrib import admin

from .models import ImagenPaquete, Paquete, PaqueteHotel, SalidaPaquete


class PaqueteHotelInline(admin.TabularInline):
    model = PaqueteHotel
    extra = 0


class SalidaInline(admin.TabularInline):
    model = SalidaPaquete
    extra = 0


class ImagenInline(admin.TabularInline):
    model = ImagenPaquete
    extra = 0


@admin.register(Paquete)
class PaqueteAdmin(admin.ModelAdmin):
    list_display = ["nombre", "operador", "precio_persona", "duracion_dias", "estado", "destacado"]
    list_filter = ["estado", "destacado", "operador"]
    search_fields = ["nombre"]
    filter_horizontal = ["destinos", "actividades", "seguros"]
    inlines = [PaqueteHotelInline, SalidaInline, ImagenInline]
