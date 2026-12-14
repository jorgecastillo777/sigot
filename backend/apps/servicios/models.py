from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from apps.comun.models import ModeloBase
from apps.comun.validators import VALIDADORES_IMAGEN, validar_telefono
from apps.destinos.models import Destino
from apps.usuarios.models import OperadorTuristico


class Hotel(ModeloBase):
    """Alojamiento. Si no tiene operador es un hotel general registrado por el administrador."""

    nombre = models.CharField(max_length=150)
    destino = models.ForeignKey(Destino, on_delete=models.PROTECT, related_name="hoteles")
    operador = models.ForeignKey(
        OperadorTuristico, on_delete=models.PROTECT, related_name="hoteles", null=True, blank=True
    )
    descripcion = models.TextField("descripción", blank=True)
    estrellas = models.PositiveSmallIntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(5)])
    direccion = models.CharField("dirección", max_length=200, blank=True)
    telefono = models.CharField(max_length=20, blank=True, validators=[validar_telefono])
    email = models.EmailField(blank=True)
    comodidades = models.CharField(max_length=255, blank=True, help_text="Separadas por coma: wifi, piscina, desayuno")
    imagen = models.ImageField(upload_to="hoteles/", blank=True, null=True, validators=VALIDADORES_IMAGEN)
    imagen_externa = models.URLField("URL de imagen externa", blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "hotel"
        verbose_name_plural = "hoteles"
        ordering = ["nombre"]
        constraints = [
            models.CheckConstraint(condition=Q(estrellas__gte=1) & Q(estrellas__lte=5), name="hotel_estrellas_1_a_5")
        ]

    def __str__(self):
        return f"{self.nombre} ({self.destino})"


class TarifaHotel(models.Model):
    SENCILLA, DOBLE, TRIPLE, FAMILIAR, SUITE = "SENCILLA", "DOBLE", "TRIPLE", "FAMILIAR", "SUITE"
    TIPOS_HABITACION = [
        (SENCILLA, "Sencilla"),
        (DOBLE, "Doble"),
        (TRIPLE, "Triple"),
        (FAMILIAR, "Familiar"),
        (SUITE, "Suite"),
    ]
    TEMPORADAS = [("BAJA", "Baja"), ("MEDIA", "Media"), ("ALTA", "Alta")]

    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="tarifas")
    tipo_habitacion = models.CharField("tipo de habitación", max_length=10, choices=TIPOS_HABITACION)
    temporada = models.CharField(max_length=5, choices=TEMPORADAS, default="MEDIA")
    capacidad = models.PositiveSmallIntegerField(default=2, validators=[MinValueValidator(1)])
    precio_noche = models.DecimalField(
        "precio por noche", max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("1"))]
    )
    habitaciones_disponibles = models.PositiveIntegerField(default=0)
    disponible = models.BooleanField(default=True)

    class Meta:
        verbose_name = "tarifa de hotel"
        verbose_name_plural = "tarifas de hotel"
        ordering = ["hotel", "precio_noche"]
        constraints = [
            models.UniqueConstraint(
                fields=["hotel", "tipo_habitacion", "temporada"], name="tarifa_unica_por_temporada"
            ),
            models.CheckConstraint(condition=Q(precio_noche__gt=0), name="tarifa_precio_positivo"),
        ]

    def __str__(self):
        return f"{self.hotel.nombre} - {self.get_tipo_habitacion_display()} ({self.get_temporada_display()})"


class Actividad(ModeloBase):
    TIPOS = [
        ("AVENTURA", "Aventura"),
        ("CULTURAL", "Cultural"),
        ("NATURALEZA", "Naturaleza"),
        ("GASTRONOMIA", "Gastronomía"),
        ("RELAX", "Descanso"),
        ("NAUTICA", "Náutica"),
        ("CITY_TOUR", "City tour"),
    ]

    nombre = models.CharField(max_length=150)
    destino = models.ForeignKey(Destino, on_delete=models.PROTECT, related_name="actividades")
    operador = models.ForeignKey(
        OperadorTuristico, on_delete=models.PROTECT, related_name="actividades", null=True, blank=True
    )
    tipo = models.CharField(max_length=12, choices=TIPOS, default="CULTURAL")
    descripcion = models.TextField("descripción")
    precio = models.DecimalField(
        max_digits=12, decimal_places=2, default=0, validators=[MinValueValidator(Decimal("0"))]
    )
    duracion_minutos = models.PositiveIntegerField("duración (minutos)", validators=[MinValueValidator(15)])
    hora_inicio = models.TimeField("hora de inicio habitual", null=True, blank=True)
    horario = models.CharField(max_length=120, blank=True, help_text="Ej. Lunes a sábado")
    cupo_maximo = models.PositiveIntegerField("cupo máximo", default=20, validators=[MinValueValidator(1)])
    incluye = models.TextField(blank=True)
    imagen = models.ImageField(upload_to="actividades/", blank=True, null=True, validators=VALIDADORES_IMAGEN)
    imagen_externa = models.URLField("URL de imagen externa", blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "actividad"
        verbose_name_plural = "actividades"
        ordering = ["nombre"]
        constraints = [models.CheckConstraint(condition=Q(precio__gte=0), name="actividad_precio_no_negativo")]

    def __str__(self):
        return self.nombre
