from decimal import Decimal

from django.db import models

from apps.comun.models import ModeloBase
from apps.reservas.models import Reserva


class Pago(ModeloBase):
    WOMPI, MANUAL = "WOMPI", "MANUAL"
    PROVEEDORES = [(WOMPI, "Wompi"), (MANUAL, "Registro manual")]

    PENDIENTE, APROBADO, RECHAZADO, ANULADO, ERROR = "PENDIENTE", "APROBADO", "RECHAZADO", "ANULADO", "ERROR"
    ESTADOS = [
        (PENDIENTE, "Pendiente"),
        (APROBADO, "Aprobado"),
        (RECHAZADO, "Rechazado"),
        (ANULADO, "Anulado"),
        (ERROR, "Error"),
    ]

    reserva = models.ForeignKey(Reserva, on_delete=models.PROTECT, related_name="pagos")
    referencia = models.CharField(max_length=40, unique=True)
    monto_centavos = models.BigIntegerField()
    moneda = models.CharField(max_length=3, default="COP")
    proveedor = models.CharField(max_length=10, choices=PROVEEDORES, default=WOMPI)
    estado = models.CharField(max_length=10, choices=ESTADOS, default=PENDIENTE)
    transaccion_id = models.CharField("ID de transacción", max_length=60, blank=True)
    metodo_pago = models.CharField("método de pago", max_length=30, blank=True)
    respuesta = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "pago"
        verbose_name_plural = "pagos"
        ordering = ["-creado"]

    def __str__(self):
        return f"{self.referencia} ({self.get_estado_display()})"

    @property
    def monto(self):
        return Decimal(self.monto_centavos) / 100
