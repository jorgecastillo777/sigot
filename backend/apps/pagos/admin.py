from django.contrib import admin

from .models import Pago


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ["referencia", "reserva", "proveedor", "estado", "monto_centavos", "creado"]
    list_filter = ["estado", "proveedor"]
    search_fields = ["referencia", "transaccion_id", "reserva__codigo"]
    readonly_fields = ["respuesta"]
