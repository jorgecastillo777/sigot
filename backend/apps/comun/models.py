from django.db import models


class ModeloBase(models.Model):
    """Agrega fechas de creación y actualización a los modelos que lo heredan."""

    creado = models.DateTimeField("creado", auto_now_add=True)
    actualizado = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        abstract = True


def ruta_imagen(instancia, nombre_archivo):
    """Guarda cada imagen en una carpeta con el nombre de su modelo (ej. imagendestino/foto.jpg)."""
    return f"{instancia._meta.model_name}/{nombre_archivo}"


class ImagenBase(models.Model):
    """Imagen de galería: archivo subido (Cloudinary/local) o URL externa."""

    imagen = models.ImageField("imagen", upload_to=ruta_imagen, blank=True, null=True)
    url_externa = models.URLField("URL externa", blank=True)
    descripcion = models.CharField("descripción", max_length=150, blank=True)
    es_principal = models.BooleanField("imagen principal", default=False)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        abstract = True
        ordering = ["-es_principal", "orden", "id"]
