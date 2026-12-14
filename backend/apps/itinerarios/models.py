from datetime import datetime, timedelta

from django.core.validators import MinValueValidator
from django.db import models

from apps.comun.models import ModeloBase
from apps.destinos.models import Destino
from apps.paquetes.models import Paquete
from apps.servicios.models import Actividad, Hotel


class Itinerario(ModeloBase):
    paquete = models.OneToOneField(Paquete, on_delete=models.CASCADE, related_name="itinerario")
    descripcion_general = models.TextField("descripción general", blank=True)

    class Meta:
        verbose_name = "itinerario"
        verbose_name_plural = "itinerarios"

    def __str__(self):
        return f"Itinerario de {self.paquete}"


class ItinerarioDia(models.Model):
    itinerario = models.ForeignKey(Itinerario, on_delete=models.CASCADE, related_name="dias")
    numero_dia = models.PositiveSmallIntegerField("día", validators=[MinValueValidator(1)])
    titulo = models.CharField("título", max_length=150)
    descripcion = models.TextField("descripción", blank=True)
    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="itinerario_dias",
        help_text="Hotel donde se pasa la noche de este día.",
    )

    class Meta:
        verbose_name = "día del itinerario"
        verbose_name_plural = "días del itinerario"
        ordering = ["numero_dia"]
        constraints = [models.UniqueConstraint(fields=["itinerario", "numero_dia"], name="itinerario_dia_unico")]

    def __str__(self):
        return f"Día {self.numero_dia}: {self.titulo}"


class ItinerarioItem(models.Model):
    """Actividad o visita programada dentro de un día, con hora y duración."""

    dia = models.ForeignKey(ItinerarioDia, on_delete=models.CASCADE, related_name="items")
    hora_inicio = models.TimeField("hora de inicio")
    duracion_minutos = models.PositiveIntegerField("duración (minutos)", validators=[MinValueValidator(5)])
    titulo = models.CharField("título", max_length=150)
    descripcion = models.TextField("descripción", blank=True)
    actividad = models.ForeignKey(
        Actividad, on_delete=models.SET_NULL, null=True, blank=True, related_name="itinerario_items"
    )
    destino = models.ForeignKey(
        Destino,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="itinerario_items",
        verbose_name="lugar turístico",
    )
    lugar = models.CharField(max_length=150, blank=True)

    class Meta:
        verbose_name = "actividad del itinerario"
        verbose_name_plural = "actividades del itinerario"
        ordering = ["hora_inicio"]

    def __str__(self):
        return f"{self.hora_inicio:%H:%M} {self.titulo}"

    @property
    def hora_fin(self):
        return (datetime.combine(datetime.today(), self.hora_inicio) + timedelta(minutes=self.duracion_minutos)).time()
