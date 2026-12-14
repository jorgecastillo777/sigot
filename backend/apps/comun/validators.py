"""Validadores reutilizables para formularios y modelos."""

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, RegexValidator

TAMANO_MAXIMO_IMAGEN_MB = 5

validar_extension_imagen = FileExtensionValidator(
    ["jpg", "jpeg", "png", "webp"], message="Formato no permitido. Use imágenes JPG, PNG o WEBP."
)


def validar_tamano_imagen(archivo):
    tamano = getattr(archivo, "size", 0) or 0
    if tamano > TAMANO_MAXIMO_IMAGEN_MB * 1024 * 1024:
        raise ValidationError(f"La imagen no puede superar {TAMANO_MAXIMO_IMAGEN_MB} MB.")


VALIDADORES_IMAGEN = [validar_extension_imagen, validar_tamano_imagen]

validar_telefono = RegexValidator(r"^\+?\d{7,15}$", "Ingrese un teléfono válido: solo números, entre 7 y 15 dígitos.")
validar_whatsapp = RegexValidator(
    r"^\d{10,15}$", "Ingrese el número con indicativo de país, sin '+' ni espacios (ej. 573001234567)."
)
validar_documento = RegexValidator(
    r"^[A-Za-z0-9-]{4,20}$", "Número de documento inválido: use entre 4 y 20 letras, números o guiones."
)
validar_nit = RegexValidator(r"^\d{6,12}(-\d)?$", "NIT inválido. Ejemplo: 900123456-7.")
