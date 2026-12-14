#!/bin/sh
# Prepara la base de datos y arranca el comando del contenedor (runserver o gunicorn).
set -e

echo "==> Esperando a PostgreSQL..."
python - <<'PY'
import os, sys, time
from urllib.parse import urlsplit

import psycopg

url = os.environ.get("DATABASE_URL", "")
if not url:
    sys.exit("Falta la variable DATABASE_URL")
partes = urlsplit(url)
print(f"    Servidor: {partes.hostname}:{partes.port} · usuario: {partes.username} · base: {partes.path.lstrip('/')}")

motivo = "sin respuesta"
for intento in range(1, 31):
    try:
        psycopg.connect(url, connect_timeout=5).close()
        print("    PostgreSQL listo")
        sys.exit(0)
    except psycopg.OperationalError as error:
        texto = str(error).strip()
        motivo = " | ".join(linea.strip() for linea in texto.splitlines() if linea.strip()) or repr(error)
    except Exception as error:  # cadena de conexión mal escrita
        sys.exit(f"DATABASE_URL no es válida ({type(error).__name__}): revise el formato postgresql://usuario:clave@host:5432/postgres")
    print(f"    Intento {intento}/30: {motivo}", flush=True)
    if "password authentication failed" in motivo or "Tenant or user not found" in motivo:
        break  # reintentar no sirve: el usuario o la contraseña están mal
    time.sleep(2)
sys.exit(f"No fue posible conectarse a PostgreSQL: {motivo}")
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
