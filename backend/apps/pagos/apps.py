from django.apps import AppConfig


class PagosConfig(AppConfig):
    """Pagos en línea de reservas con la pasarela Wompi (Colombia, COP)."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.pagos"
    verbose_name = "Pagos"
