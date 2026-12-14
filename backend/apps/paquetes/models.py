from datetime import timedelta
from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q
from django.utils import timezone

from apps.comun.models import ImagenBase, ModeloBase
from apps.comun.utils import slug_unico
from apps.destinos.models import Destino
from apps.servicios.models import Actividad, Hotel, TarifaHotel
from apps.usuarios.models import OperadorTuristico


class Paquete(ModeloBase):
    BORRADOR, PUBLICADO, INACTIVO = "BORRADOR", "PUBLICADO", "INACTIVO"
    ESTADOS = [(BORRADOR, "Borrador"), (PUBLICADO, "Publicado"), (INACTIVO, "Inactivo")]

    operador = models.ForeignKey(OperadorTuristico, on_delete=models.PROTECT, related_name="paquetes")
    nombre = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    descripcion_corta = models.CharField("descripción corta", max_length=255)
    descripcion = models.TextField("descripción")
    precio_persona = models.DecimalField(
        "precio por persona", max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("1"))]
    )
    duracion_dias = models.PositiveSmallIntegerField(
        "duración (días)", validators=[MinValueValidator(1), MaxValueValidator(60)]
    )
    noches = models.PositiveSmallIntegerField(default=0)
    personas_minimas = models.PositiveSmallIntegerField(
        "mínimo de personas", default=1, validators=[MinValueValidator(1)]
    )
    incluye = models.TextField(blank=True)
    no_incluye = models.TextField(blank=True)
    recomendaciones = models.TextField(blank=True)
    estado = models.CharField(max_length=10, choices=ESTADOS, default=BORRADOR)
    destacado = models.BooleanField(default=False)
    destinos = models.ManyToManyField(Destino, related_name="paquetes")
    actividades = models.ManyToManyField(Actividad, related_name="paquetes", blank=True)
    hoteles = models.ManyToManyField(Hotel, through="PaqueteHotel", related_name="paquetes", blank=True)
    seguros = models.ManyToManyField(
        "seguros.Seguro", related_name="paquetes", blank=True, verbose_name="seguros sugeridos"
    )

    class Meta:
        verbose_name = "paquete turístico"
        verbose_name_plural = "paquetes turísticos"
        ordering = ["-destacado", "-creado"]
        indexes = [models.Index(fields=["estado", "destacado"])]
        constraints = [
            models.CheckConstraint(condition=Q(precio_persona__gt=0), name="paquete_precio_positivo"),
            models.CheckConstraint(condition=Q(noches__lte=F("duracion_dias")), name="paquete_noches_validas"),
        ]

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slug_unico(self, self.nombre)
        super().save(*args, **kwargs)

    @property
    def esta_publicado(self):
        return self.estado == self.PUBLICADO and self.operador.aprobado

    @property
    def imagen_principal(self):
        imagenes = list(self.imagenes.all())
        return imagenes[0] if imagenes else None

    def ofertas_vigentes(self, fecha=None):
        """Usa la precarga 'ofertas_vigentes_cache' si existe (evita consultas repetidas en listados)."""
        if fecha is None and hasattr(self, "ofertas_vigentes_cache"):
            return list(self.ofertas_vigentes_cache)
        from apps.ofertas.models import Oferta

        return list(Oferta.objects.vigentes(fecha).filter(paquetes=self))

    def mejor_oferta(self, fecha=None):
        ofertas = self.ofertas_vigentes(fecha)
        if not ofertas:
            return None
        return max(ofertas, key=lambda oferta: oferta.descuento_para(self.precio_persona))

    def descuento_persona(self, fecha=None):
        oferta = self.mejor_oferta(fecha)
        return oferta.descuento_para(self.precio_persona) if oferta else Decimal("0")

    def precio_final(self, fecha=None):
        return self.precio_persona - self.descuento_persona(fecha)

    def salidas_futuras(self):
        if hasattr(self, "salidas_futuras_cache"):
            return list(self.salidas_futuras_cache)
        return list(self.salidas.filter(activa=True, fecha_salida__gt=timezone.localdate()).order_by("fecha_salida"))


class PaqueteHotel(models.Model):
    paquete = models.ForeignKey(Paquete, on_delete=models.CASCADE, related_name="paquete_hoteles")
    hotel = models.ForeignKey(Hotel, on_delete=models.PROTECT, related_name="paquete_hoteles")
    noches = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1)])
    tipo_habitacion = models.CharField(max_length=10, choices=TarifaHotel.TIPOS_HABITACION, default=TarifaHotel.DOBLE)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = "hotel del paquete"
        verbose_name_plural = "hoteles del paquete"
        ordering = ["orden", "id"]
        constraints = [models.UniqueConstraint(fields=["paquete", "hotel"], name="paquete_hotel_unico")]


class ImagenPaquete(ImagenBase):
    paquete = models.ForeignKey(Paquete, on_delete=models.CASCADE, related_name="imagenes")

    class Meta(ImagenBase.Meta):
        verbose_name = "imagen de paquete"
        verbose_name_plural = "imágenes de paquetes"


class SalidaPaquete(ModeloBase):
    """Fecha de salida programada de un paquete con sus cupos (disponibilidad)."""

    paquete = models.ForeignKey(Paquete, on_delete=models.CASCADE, related_name="salidas")
    fecha_salida = models.DateField("fecha de salida")
    cupos_totales = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    cupos_disponibles = models.PositiveIntegerField()
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "salida"
        verbose_name_plural = "salidas"
        ordering = ["fecha_salida"]
        constraints = [
            models.UniqueConstraint(fields=["paquete", "fecha_salida"], name="salida_unica_por_fecha"),
            models.CheckConstraint(condition=Q(cupos_disponibles__lte=F("cupos_totales")), name="salida_cupos_validos"),
        ]

    def __str__(self):
        return f"{self.paquete.nombre} - {self.fecha_salida:%d/%m/%Y}"

    @property
    def fecha_regreso(self):
        return self.fecha_salida + timedelta(days=self.paquete.duracion_dias - 1)

    @property
    def cupos_vendidos(self):
        return self.cupos_totales - self.cupos_disponibles

    @property
    def reservable(self):
        return self.activa and self.fecha_salida > timezone.localdate() and self.cupos_disponibles > 0
