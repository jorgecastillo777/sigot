from django.apps import AppConfig


class TurismoConfig(AppConfig):
    """Modelo de BD v2 de turismo de naturaleza (Madrevieja Videles), esquema "turismo" en Supabase."""

    name = "apps.turismo"
    label = "turismo"
    verbose_name = "Turismo de naturaleza - Madrevieja Videles"
    default_auto_field = "django.db.models.AutoField"

    def ready(self):
        from . import senales  # noqa: F401  (protege las tablas de Django en Supabase)
