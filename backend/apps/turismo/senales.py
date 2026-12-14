"""Protección de las tablas de Django (usuarios, reservas, pagos...) cuando la BD es Supabase.

Supabase publica el esquema "public" en su API REST, y ahí Django crea sus tablas. Tras cada
migración se les activa RLS y se les quitan los permisos a los roles anon y authenticated:
solo este backend (dueño de las tablas) puede leerlas. En un PostgreSQL normal no hace nada.
"""

from django.db import connection
from django.db.models.signals import post_migrate
from django.dispatch import receiver

SQL = """
DO $$
DECLARE t text;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'anon') THEN
        RETURN;  -- no es Supabase
    END IF;
    FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = 'public'
    LOOP
        EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', t);
        EXECUTE format('REVOKE ALL ON public.%I FROM anon, authenticated', t);
    END LOOP;
END $$;
"""


@receiver(post_migrate)
def proteger_tablas_django(sender, **kwargs):
    if sender.name == "apps.turismo" and connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute(SQL)
