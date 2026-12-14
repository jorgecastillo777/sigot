"""Da al rol Operador el permiso del módulo de turismo de naturaleza (el Administrador ya los tiene todos)."""
from django.db import migrations

PERMISO = "turismo.gestionar"


def agregar(apps, schema_editor):
    Rol = apps.get_model("usuarios", "Rol")
    for rol in Rol.objects.filter(codigo="OPERADOR"):
        if PERMISO not in rol.permisos:
            rol.permisos = [*rol.permisos, PERMISO]
            rol.save(update_fields=["permisos"])


def quitar(apps, schema_editor):
    Rol = apps.get_model("usuarios", "Rol")
    for rol in Rol.objects.filter(codigo="OPERADOR"):
        rol.permisos = [p for p in rol.permisos if p != PERMISO]
        rol.save(update_fields=["permisos"])


class Migration(migrations.Migration):
    dependencies = [("usuarios", "0002_roles_iniciales")]
    operations = [migrations.RunPython(agregar, quitar)]
