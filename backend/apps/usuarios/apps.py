from django.apps import AppConfig


class UsuariosConfig(AppConfig):
    """Módulo 1: usuarios, roles, permisos y operadores turísticos."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.usuarios"
    verbose_name = "Usuarios y roles"
