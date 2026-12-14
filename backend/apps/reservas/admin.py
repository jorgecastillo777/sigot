from django.contrib import admin

from .models import Cotizacion, HistorialEstadoReserva, Reserva, Viajero


class ViajeroInline(admin.TabularInline):
    model = Viajero
    extra = 0


class HistorialInline(admin.TabularInline):
    model = HistorialEstadoReserva
    extra = 0
    readonly_fields = ["estado_anterior", "estado_nuevo", "usuario", "comentario", "fecha"]


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ["codigo", "cliente", "salida", "tipo", "num_personas", "total", "estado", "creado"]
    list_filter = ["estado", "tipo"]
    search_fields = ["codigo", "cliente__email"]
    inlines = [ViajeroInline, HistorialInline]


@admin.register(Cotizacion)
class CotizacionAdmin(admin.ModelAdmin):
    list_display = ["codigo", "operador", "paquete", "nombre_cliente", "total", "estado", "vigencia_hasta"]
    list_filter = ["estado"]
