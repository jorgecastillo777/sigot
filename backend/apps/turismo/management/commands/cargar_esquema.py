"""Crea el esquema "turismo" ejecutando el script SQL del modelo (el mismo que se pega en Supabase).

Uso local:  python manage.py cargar_esquema --si-falta
En Supabase no hace falta: el script (backend/scripts/supabase_turismo_madrevieja.sql) ya se
ejecutó desde el SQL Editor.
Siempre aplica además el territorio del Valle del Cauca (42 municipios), que es idempotente.
"""

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection

ROLES_SUPABASE = """
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'anon') THEN CREATE ROLE anon NOLOGIN; END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'authenticated') THEN
        CREATE ROLE authenticated NOLOGIN; END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'service_role') THEN
        CREATE ROLE service_role NOLOGIN BYPASSRLS; END IF;
END $$;
"""


def esquema_existe() -> bool:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM pg_namespace WHERE nspname = 'turismo'")
        return cursor.fetchone() is not None


def cargar_esquema():
    """Ejecuta el script completo. Los roles de Supabase se crean si no existen (PostgreSQL local)."""
    script = settings.ESQUEMA_SQL.read_text(encoding="utf-8")
    with connection.cursor() as cursor:
        cursor.execute(ROLES_SUPABASE)
        cursor.execute(script)
        cursor.execute("SET search_path TO public")
    cargar_territorio()


def cargar_territorio():
    """Municipios del Valle del Cauca: no duplica ni borra (ON CONFLICT DO NOTHING)."""
    with connection.cursor() as cursor:
        cursor.execute(settings.TERRITORIO_SQL.read_text(encoding="utf-8"))
        cursor.execute("SELECT count(*) FROM turismo.municipio")
        return cursor.fetchone()[0]


class Command(BaseCommand):
    help = "Crea el esquema turismo con el script SQL del modelo (borra y recrea si ya existe)."

    def add_arguments(self, parser):
        parser.add_argument("--si-falta", action="store_true", help="Solo si el esquema todavía no existe.")

    def handle(self, *args, **opciones):
        if opciones["si_falta"] and esquema_existe():
            total = cargar_territorio()
            self.stdout.write(f"El esquema turismo ya existe: solo se actualizó el territorio ({total} municipios).")
            return
        cargar_esquema()
        self.stdout.write(self.style.SUCCESS("Esquema turismo creado con sus datos de prueba."))
