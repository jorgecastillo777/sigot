from django.contrib import admin

from .models import ReporteGenerado


@admin.register(ReporteGenerado)
class ReporteGeneradoAdmin(admin.ModelAdmin):
    list_display = ["tipo", "formato", "generado_por", "fecha"]
    list_filter = ["tipo", "formato"]
