from django.contrib import admin

from .models import Actividad, Hotel, TarifaHotel


class TarifaInline(admin.TabularInline):
    model = TarifaHotel
    extra = 0


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ["nombre", "destino", "estrellas", "operador", "activo"]
    list_filter = ["estrellas", "activo", "destino"]
    search_fields = ["nombre"]
    inlines = [TarifaInline]


@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    list_display = ["nombre", "destino", "tipo", "precio", "duracion_minutos", "activo"]
    list_filter = ["tipo", "activo", "destino"]
    search_fields = ["nombre"]
