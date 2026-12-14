from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Utilidades compartidas: permisos, paginación, errores, correo, almacenamiento y datos demo."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.comun"
    label = "comun"
    verbose_name = "Núcleo"
