"""Retira el módulo de chatbot (decisión del Product Owner).

Quita el permiso "chatbot.gestionar" de los roles y elimina las tablas, permisos y registros
de migración de la antigua app "chatbot", si existen. No toca ningún otro dato.
"""

from django.db import migrations

PERMISO = "chatbot.gestionar"

LIMPIEZA_SQL = """
DROP TABLE IF EXISTS chatbot_conversacionchatbot;
DROP TABLE IF EXISTS chatbot_preguntafrecuente;
DELETE FROM auth_permission
 WHERE content_type_id IN (SELECT id FROM django_content_type WHERE app_label = 'chatbot');
DELETE FROM django_content_type WHERE app_label = 'chatbot';
DELETE FROM django_migrations WHERE app = 'chatbot';
"""


def quitar_permiso(apps, schema_editor):
    Rol = apps.get_model("usuarios", "Rol")
    for rol in Rol.objects.all():
        if PERMISO in (rol.permisos or []):
            rol.permisos = [p for p in rol.permisos if p != PERMISO]
            rol.save(update_fields=["permisos"])


class Migration(migrations.Migration):
    dependencies = [
        ("usuarios", "0003_permiso_turismo"),
        ("contenttypes", "0002_remove_content_type_name"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]
    operations = [
        migrations.RunPython(quitar_permiso, migrations.RunPython.noop),
        migrations.RunSQL(LIMPIEZA_SQL, migrations.RunSQL.noop),
    ]
