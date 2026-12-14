from django.conf import settings
from django.db import models


class ReporteGenerado(models.Model):
    """Registro de cada reporte exportado (auditoría)."""

    PDF, EXCEL = "PDF", "XLSX"
    FORMATOS = [(PDF, "PDF"), (EXCEL, "Excel")]

    tipo = models.CharField(max_length=40)
    formato = models.CharField(max_length=4, choices=FORMATOS)
    filtros = models.JSONField(default=dict, blank=True)
    generado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="reportes"
    )
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "reporte generado"
        verbose_name_plural = "reportes generados"
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.tipo} ({self.formato}) - {self.fecha:%d/%m/%Y %H:%M}"
