"""Piezas comunes de los modelos.

Las tablas ya existen en Supabase (las crea el script SQL), por eso todos los modelos usan
managed = False: Django las lee y escribe, pero nunca las crea ni las altera.
"""

from django.db import models
from django.db.models.functions import Now


def tabla(nombre: str) -> str:
    """Nombre calificado con el esquema: Django lo convierte en "turismo"."<nombre>"."""
    return f'turismo"."{nombre}'


class ModeloTurismo(models.Model):
    class Meta:
        abstract = True
        managed = False


class ConAuditoria(ModeloTurismo):
    """creado_en lo pone la base de datos; actualizado_en lo mantiene un trigger."""

    creado_en = models.DateTimeField(db_default=Now(), editable=False)
    actualizado_en = models.DateTimeField(db_default=Now(), editable=False)

    class Meta(ModeloTurismo.Meta):
        abstract = True


class Catalogo(ModeloTurismo):
    """Estructura común de las 23 tablas cat_* (cat_riesgo tiene la suya)."""

    codigo = models.CharField(max_length=40, unique=True)
    nombre = models.CharField(max_length=150)
    descripcion = models.CharField(max_length=300, blank=True, null=True)
    esta_activo = models.BooleanField(default=True)

    class Meta(ModeloTurismo.Meta):
        abstract = True
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


def fk(modelo, columna, nulo=False, **extra):
    """ForeignKey con el nombre de columna del modelo (id_...).

    DO_NOTHING: las reglas de borrado (RESTRICT o CASCADE) las aplica PostgreSQL, que es la
    fuente de verdad; si un borrado no se permite, la API responde 409 con un mensaje claro.
    """
    return models.ForeignKey(modelo, models.DO_NOTHING, db_column=columna, null=nulo, blank=nulo, **extra)


def fk_padre(modelo, columna, related_name):
    """ForeignKey hacia la tabla dueña del registro (en la BD es ON DELETE CASCADE)."""
    return fk(modelo, columna, related_name=related_name)
