from django.contrib import admin

from .models import Seguro


@admin.register(Seguro)
class SeguroAdmin(admin.ModelAdmin):
    list_display = ["nombre", "aseguradora", "tipo_cobro", "costo", "activo"]
    list_filter = ["tipo_cobro", "activo"]
