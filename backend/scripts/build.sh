#!/usr/bin/env bash
# Construcción sin Docker (alternativa al despliegue por imagen de GHCR): Build Command = bash scripts/build.sh
# La base de datos es Supabase (PostgreSQL): DATABASE_URL = URI del "Session pooler".
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate --no-input                # tablas de SIGOT en el esquema public
python manage.py cargar_esquema --si-falta         # esquema turismo, solo si no se pegó el script en Supabase
python manage.py seed_demo --si-vacia              # datos de demostración, solo la primera vez
