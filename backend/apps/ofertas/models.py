from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q
from django.utils import timezone

from apps.comun.models import ModeloBase
from apps.comun.utils import formato_cop, redondear
from apps.comun.validators import VALIDADORES_IMAGEN
from apps.usuarios.models import OperadorTuristico


class OfertaQuerySet(models.QuerySet):
    def vigentes(self, fecha=None):
        fecha = fecha or timezone.localdate()
        return self.filter(activa=True, fecha_inicio__lte=fecha, fecha_fin__gte=fecha)


class Oferta(ModeloBase):
    PORCENTAJE = "PORCENTAJE"
    VALOR_FIJO = "VALOR_FIJO"
    TIPOS = [(PORCENTAJE, "Porcentaje"), (VALOR_FIJO, "Valor fijo por persona")]

    operador = models.ForeignKey(
        OperadorTuristico,
        on_delete=models.CASCADE,
        related_name="ofertas",
        null=True,
        blank=True,
        help_text="Vacío = oferta general creada por el administrador.",
    )
    titulo = models.CharField("título", max_length=120)
    descripcion = models.TextField("descripción", blank=True)
    tipo_descuento = models.CharField(max_length=10, choices=TIPOS, default=PORCENTAJE)
    valor = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    paquetes = models.ManyToManyField("paquetes.Paquete", related_name="ofertas")
    destacada = models.BooleanField(default=False)
    activa = models.BooleanField(default=True)
    imagen = models.ImageField(upload_to="ofertas/", blank=True, null=True, validators=VALIDADORES_IMAGEN)
    imagen_externa = models.URLField("URL de imagen externa", blank=True)

    objects = OfertaQuerySet.as_manager()

    class Meta:
        verbose_name = "oferta"
        verbose_name_plural = "ofertas"
        ordering = ["-fecha_inicio"]
        constraints = [
            models.CheckConstraint(condition=Q(fecha_fin__gte=F("fecha_inicio")), name="oferta_fechas_validas"),
            models.CheckConstraint(condition=Q(valor__gt=0), name="oferta_valor_positivo"),
            models.CheckConstraint(
                condition=~Q(tipo_descuento="PORCENTAJE") | Q(valor__lte=100), name="oferta_porcentaje_maximo_100"
            ),
        ]

    def __str__(self):
        return self.titulo

    def descuento_para(self, precio) -> Decimal:
        """Descuento por persona que esta oferta aplica sobre un precio."""
        if self.tipo_descuento == self.PORCENTAJE:
            return redondear(Decimal(precio) * self.valor / 100)
        return min(self.valor, Decimal(precio))

    @property
    def etiqueta(self):
        if self.tipo_descuento == self.PORCENTAJE:
            return f"-{self.valor.normalize():f}%"
        return f"-{formato_cop(self.valor)}"

    @property
    def estado(self):
        hoy = timezone.localdate()
        if not self.activa:
            return "INACTIVA"
        if self.fecha_inicio > hoy:
            return "PROGRAMADA"
        if self.fecha_fin < hoy:
            return "VENCIDA"
        return "VIGENTE"
