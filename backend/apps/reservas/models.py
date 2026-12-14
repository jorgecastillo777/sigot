from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from apps.comun.models import ModeloBase
from apps.comun.validators import validar_documento, validar_telefono
from apps.paquetes.models import Paquete, SalidaPaquete
from apps.seguros.models import Seguro
from apps.usuarios.models import TIPOS_DOCUMENTO, OperadorTuristico

MIN_GRUPO = settings.SIGOT["MIN_PERSONAS_GRUPO"]


class Reserva(ModeloBase):
    INDIVIDUAL, GRUPAL = "INDIVIDUAL", "GRUPAL"
    TIPOS = [(INDIVIDUAL, "Individual"), (GRUPAL, "Grupal")]

    PENDIENTE, CONFIRMADA, PAGADA, COMPLETADA, CANCELADA = (
        "PENDIENTE",
        "CONFIRMADA",
        "PAGADA",
        "COMPLETADA",
        "CANCELADA",
    )
    ESTADOS = [
        (PENDIENTE, "Pendiente"),
        (CONFIRMADA, "Confirmada"),
        (PAGADA, "Pagada"),
        (COMPLETADA, "Completada"),
        (CANCELADA, "Cancelada"),
    ]
    # Cambios de estado permitidos.
    TRANSICIONES = {
        PENDIENTE: {CONFIRMADA, PAGADA, CANCELADA},
        CONFIRMADA: {PAGADA, CANCELADA},
        PAGADA: {COMPLETADA, CANCELADA},
        COMPLETADA: set(),
        CANCELADA: set(),
    }

    codigo = models.CharField("código", max_length=20, unique=True)
    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reservas")
    salida = models.ForeignKey(SalidaPaquete, on_delete=models.PROTECT, related_name="reservas")
    tipo = models.CharField(max_length=10, choices=TIPOS, default=INDIVIDUAL)
    nombre_grupo = models.CharField("nombre del grupo", max_length=120, blank=True)
    num_personas = models.PositiveSmallIntegerField("número de personas", validators=[MinValueValidator(1)])
    precio_persona = models.DecimalField(max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
    descuento = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0"))
    total_seguros = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0"))
    total = models.DecimalField(max_digits=14, decimal_places=2)
    oferta = models.ForeignKey(
        "ofertas.Oferta", on_delete=models.SET_NULL, null=True, blank=True, related_name="reservas"
    )
    estado = models.CharField(max_length=10, choices=ESTADOS, default=PENDIENTE)
    observaciones = models.TextField(blank=True)
    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reservas_registradas"
    )

    class Meta:
        verbose_name = "reserva"
        verbose_name_plural = "reservas"
        ordering = ["-creado"]
        indexes = [models.Index(fields=["estado"]), models.Index(fields=["creado"])]
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo="INDIVIDUAL", num_personas__lt=MIN_GRUPO)
                | Q(tipo="GRUPAL", num_personas__gte=MIN_GRUPO),
                name="reserva_tipo_segun_personas",
            ),
            models.CheckConstraint(condition=Q(total__gte=0), name="reserva_total_no_negativo"),
        ]

    def __str__(self):
        return self.codigo

    @property
    def paquete(self) -> Paquete:
        return self.salida.paquete

    @property
    def puede_pagarse(self):
        from django.utils import timezone

        return self.estado in (self.PENDIENTE, self.CONFIRMADA) and self.salida.fecha_salida > timezone.localdate()


class Viajero(models.Model):
    reserva = models.ForeignKey(Reserva, on_delete=models.CASCADE, related_name="viajeros")
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    tipo_documento = models.CharField(max_length=3, choices=TIPOS_DOCUMENTO, default="CC")
    numero_documento = models.CharField(max_length=20, validators=[validar_documento])
    fecha_nacimiento = models.DateField(null=True, blank=True)
    telefono = models.CharField(max_length=20, blank=True, validators=[validar_telefono])
    email = models.EmailField(blank=True)
    es_titular = models.BooleanField(default=False)
    seguros = models.ManyToManyField(Seguro, through="SeguroViajero", related_name="viajeros", blank=True)

    class Meta:
        verbose_name = "viajero"
        verbose_name_plural = "viajeros"
        ordering = ["-es_titular", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["reserva", "tipo_documento", "numero_documento"], name="viajero_unico_por_reserva"
            )
        ]

    def __str__(self):
        return f"{self.nombres} {self.apellidos}"


class SeguroViajero(models.Model):
    viajero = models.ForeignKey(Viajero, on_delete=models.CASCADE, related_name="seguros_aplicados")
    seguro = models.ForeignKey(Seguro, on_delete=models.PROTECT, related_name="aplicaciones")
    costo_aplicado = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = "seguro del viajero"
        verbose_name_plural = "seguros de los viajeros"
        constraints = [models.UniqueConstraint(fields=["viajero", "seguro"], name="seguro_viajero_unico")]


class HistorialEstadoReserva(models.Model):
    reserva = models.ForeignKey(Reserva, on_delete=models.CASCADE, related_name="historial")
    estado_anterior = models.CharField(max_length=10, blank=True)
    estado_nuevo = models.CharField(max_length=10, choices=Reserva.ESTADOS)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    comentario = models.CharField(max_length=255, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "historial de estado"
        verbose_name_plural = "historial de estados"
        ordering = ["fecha", "id"]


class Cotizacion(ModeloBase):
    BORRADOR, ENVIADA, ACEPTADA, RECHAZADA, CONVERTIDA = "BORRADOR", "ENVIADA", "ACEPTADA", "RECHAZADA", "CONVERTIDA"
    ESTADOS = [
        (BORRADOR, "Borrador"),
        (ENVIADA, "Enviada"),
        (ACEPTADA, "Aceptada"),
        (RECHAZADA, "Rechazada"),
        (CONVERTIDA, "Convertida en reserva"),
    ]

    codigo = models.CharField("código", max_length=20, unique=True)
    operador = models.ForeignKey(OperadorTuristico, on_delete=models.CASCADE, related_name="cotizaciones")
    paquete = models.ForeignKey(Paquete, on_delete=models.PROTECT, related_name="cotizaciones")
    salida = models.ForeignKey(
        SalidaPaquete, on_delete=models.SET_NULL, null=True, blank=True, related_name="cotizaciones"
    )
    nombre_cliente = models.CharField(max_length=150)
    email_cliente = models.EmailField()
    telefono_cliente = models.CharField(max_length=20, blank=True, validators=[validar_telefono])
    num_personas = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    seguro = models.ForeignKey(Seguro, on_delete=models.SET_NULL, null=True, blank=True, related_name="cotizaciones")
    precio_persona = models.DecimalField(max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
    descuento = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0"))
    total_seguros = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0"))
    total = models.DecimalField(max_digits=14, decimal_places=2)
    vigencia_hasta = models.DateField()
    estado = models.CharField(max_length=10, choices=ESTADOS, default=BORRADOR)
    observaciones = models.TextField(blank=True)
    reserva = models.OneToOneField(Reserva, on_delete=models.SET_NULL, null=True, blank=True, related_name="cotizacion")
    creada_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = "cotización"
        verbose_name_plural = "cotizaciones"
        ordering = ["-creado"]

    def __str__(self):
        return self.codigo
