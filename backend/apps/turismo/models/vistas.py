"""Sección 10 del modelo: las dos vistas de consulta (solo lectura)."""

from django.db import models

from .base import ModeloTurismo, tabla


class PortafolioRecorrido(ModeloTurismo):
    recorrido = models.OneToOneField(
        "Recorrido", models.DO_NOTHING, primary_key=True, db_column="id_recorrido", related_name="+"
    )
    nombre = models.CharField(max_length=150, db_column="recorrido")
    eslogan = models.CharField(max_length=250, null=True)
    modalidad = models.CharField(max_length=150)
    prestador_lider = models.CharField(max_length=150)
    duracion_minutos = models.IntegerField(null=True)
    nivel_dificultad = models.CharField(max_length=150, null=True)
    cantidad_minima_visitantes = models.SmallIntegerField(null=True)
    cantidad_maxima_visitantes = models.SmallIntegerField(null=True)
    punto_encuentro = models.CharField(max_length=250, null=True)
    tarifa_desde_cop = models.DecimalField(max_digits=12, decimal_places=2, null=True)
    estado = models.CharField(max_length=150)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("vw_portafolio_recorrido")
        ordering = ["nombre"]


class AvanceAlistamiento(ModeloTurismo):
    recorrido = models.OneToOneField(
        "Recorrido", models.DO_NOTHING, primary_key=True, db_column="id_recorrido", related_name="+"
    )
    nombre = models.CharField(max_length=150, db_column="recorrido")
    items_cumplidos = models.IntegerField()
    items_totales = models.IntegerField()

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("vw_avance_alistamiento")
