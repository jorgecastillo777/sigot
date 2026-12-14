from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.comun.models import ImagenBase, ModeloBase
from apps.comun.utils import slug_unico


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField("descripción", blank=True)
    icono = models.CharField(max_length=40, blank=True, help_text="Nombre del ícono para el frontend, ej. 'palmtree'.")
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "categoría"
        verbose_name_plural = "categorías"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Destino(ModeloBase):
    nombre = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    categoria = models.ForeignKey(
        Categoria, on_delete=models.PROTECT, related_name="destinos", verbose_name="categoría"
    )
    descripcion_corta = models.CharField("descripción corta", max_length=255)
    descripcion = models.TextField("descripción")
    ciudad = models.CharField(max_length=80)
    departamento = models.CharField(max_length=80)
    pais = models.CharField("país", max_length=60, default="Colombia")
    latitud = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("-90")), MaxValueValidator(Decimal("90"))],
    )
    longitud = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("-180")), MaxValueValidator(Decimal("180"))],
    )
    clima = models.CharField(max_length=80, blank=True)
    mejor_epoca = models.CharField("mejor época para viajar", max_length=120, blank=True)
    destacado = models.BooleanField(default=False)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "destino"
        verbose_name_plural = "destinos"
        ordering = ["-destacado", "nombre"]
        indexes = [models.Index(fields=["departamento"]), models.Index(fields=["activo", "destacado"])]

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slug_unico(self, self.nombre)
        super().save(*args, **kwargs)

    @property
    def imagen_principal(self):
        imagenes = list(self.imagenes.all())
        return imagenes[0] if imagenes else None


class ImagenDestino(ImagenBase):
    destino = models.ForeignKey(Destino, on_delete=models.CASCADE, related_name="imagenes")

    class Meta(ImagenBase.Meta):
        verbose_name = "imagen de destino"
        verbose_name_plural = "imágenes de destinos"
