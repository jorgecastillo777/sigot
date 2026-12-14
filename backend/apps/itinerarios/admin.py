from django.contrib import admin

from .models import Itinerario, ItinerarioDia, ItinerarioItem


class DiaInline(admin.StackedInline):
    model = ItinerarioDia
    extra = 0


@admin.register(Itinerario)
class ItinerarioAdmin(admin.ModelAdmin):
    list_display = ["paquete", "actualizado"]
    inlines = [DiaInline]


@admin.register(ItinerarioItem)
class ItinerarioItemAdmin(admin.ModelAdmin):
    list_display = ["titulo", "dia", "hora_inicio", "duracion_minutos"]
