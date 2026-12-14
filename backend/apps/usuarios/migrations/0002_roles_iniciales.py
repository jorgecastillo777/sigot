"""Crea los roles del sistema con sus permisos por defecto."""
from django.db import migrations

ROLES = [
    ("ADMIN", "Administrador", "Acceso total a la plataforma."),
    ("OPERADOR", "Operador turístico", "Gestiona su empresa, paquetes, itinerarios, reservas y cotizaciones."),
    ("CLIENTE", "Cliente", "Consulta destinos y paquetes, reserva y paga en línea."),
]


def crear_roles(apps, schema_editor):
    from apps.usuarios.permisos import PERMISOS_POR_DEFECTO

    Rol = apps.get_model("usuarios", "Rol")
    for codigo, nombre, descripcion in ROLES:
        Rol.objects.update_or_create(
            codigo=codigo,
            defaults={"nombre": nombre, "descripcion": descripcion, "permisos": PERMISOS_POR_DEFECTO[codigo]},
        )


class Migration(migrations.Migration):
    dependencies = [("usuarios", "0001_initial")]
    operations = [migrations.RunPython(crear_roles, migrations.RunPython.noop)]
