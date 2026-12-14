#!/bin/sh
# Prepara la base de datos y arranca el comando del contenedor (runserver o gunicorn).
set -e

echo "==> Esperando a PostgreSQL..."
python - <<'PY'
import os, sys, time
import psycopg
url = os.environ.get("DATABASE_URL", "")
if not url:
    sys.exit("Falta la variable DATABASE_URL")
for intento in range(30):
    try:
        psycopg.connect(url, connect_timeout=3).close()
        print("    PostgreSQL listo")
        break
    except psycopg.OperationalError:
        time.sleep(2)
else:
    sys.exit("No fue posible conectarse a PostgreSQL")
PY

if [ "${PREPARAR_BD:-1}" = "1" ]; then
    echo "==> Migraciones (esquema public de SIGOT)"
    python manage.py migrate --no-input
    echo "==> Esquema turismo y territorio del Valle del Cauca"
    python manage.py cargar_esquema --si-falta
    if [ "${CARGAR_DEMO:-1}" = "1" ]; then
        echo "==> Datos de demostración (solo si la base está vacía)"
        python manage.py seed_demo --si-vacia
    fi
fi

exec "$@"
