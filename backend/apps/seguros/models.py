from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from apps.comun.models import ModeloBase


class Seguro(ModeloBase):
    POR_PERSONA = "POR_PERSONA"
    POR_PERSONA_DIA = "POR_PERSONA_DIA"
    TIPOS_COBRO = [(POR_PERSONA, "Valor único por persona"), (POR_PERSONA_DIA, "Por persona y por día")]

    nombre = models.CharField(max_length=120)
    aseguradora = models.CharField(max_length=120)
    descripcion = models.TextField("descripción", blank=True)
    cobertura = models.TextField()
    tipo_cobro = models.CharField(max_length=16, choices=TIPOS_COBRO, default=POR_PERSONA_DIA)
    costo = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0"))])
    valor_asegurado = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "seguro"
        verbose_name_plural = "seguros"
        ordering = ["costo"]
        constraints = [
            models.UniqueConstraint(fields=["nombre", "aseguradora"], name="seguro_unico_por_aseguradora"),
            models.CheckConstraint(condition=Q(costo__gte=0), name="seguro_costo_no_negativo"),
        ]

    def __str__(self):
        return f"{self.nombre} - {self.aseguradora}"

    def calcular_costo(self, dias: int) -> Decimal:
        """Costo del seguro para un viajero según la duración del viaje."""
        if self.tipo_cobro == self.POR_PERSONA_DIA:
            return self.costo * max(int(dias), 1)
        return self.costo
