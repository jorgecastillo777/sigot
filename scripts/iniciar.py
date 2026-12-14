"""
SIGOT - Arranque local en un solo paso.

Ábralo en Visual Studio Code y ejecútelo (botón ▶ "Run Python File" o F5 con "Iniciar SIGOT"),
o desde una terminal en la carpeta raíz del proyecto:

    python scripts/iniciar.py                 # prepara todo y arranca API (8000) + frontend (5173)
    python scripts/iniciar.py --solo-backend  # solo la API Django
    python scripts/iniciar.py --pruebas       # corre las pruebas automáticas del backend
    python scripts/iniciar.py --preparar      # solo instala, migra y carga datos; no arranca nada

La primera vez crea el entorno virtual backend/.venv, instala las dependencias, copia los
archivos .env.example a .env, aplica las migraciones y carga los datos de demostración.
Las siguientes veces solo arranca (reinstala únicamente si cambian los requirements o el package.json).

Requisitos: Python 3.12 o superior y, para el frontend, Node.js 20 o superior.

Avanzado: la variable de entorno SIGOT_VENV permite guardar el entorno virtual en otra carpeta
(útil si la ruta del proyecto es muy larga para Windows).
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent  # este archivo vive en scripts/
BACKEND = RAIZ / "backend"
FRONTEND = RAIZ / "frontend"
VENV = Path(os.environ["SIGOT_VENV"]).resolve() if os.environ.get("SIGOT_VENV") else BACKEND / ".venv"
PYTHON_VENV = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


# Evita errores con tildes cuando la salida se redirige a un archivo o a otra herramienta.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def paso(texto):
    print(f"\n==> {texto}", flush=True)


def ejecutar(comando, carpeta):
    """Ejecuta un comando y detiene el script si falla."""
    resultado = subprocess.run([str(c) for c in comando], cwd=carpeta)
    if resultado.returncode != 0:
        sys.exit(f"\nError: falló el comando: {' '.join(str(c) for c in comando)}")


def huella(*archivos):
    """Resumen de los archivos de dependencias, para reinstalar solo cuando cambian."""
    sha = hashlib.sha256()
    for archivo in archivos:
        if archivo.exists():
            sha.update(archivo.read_bytes())
    return sha.hexdigest()


def requiere_instalar(marca, valor):
    return not marca.exists() or marca.read_text(encoding="utf-8").strip() != valor


def copiar_env(carpeta):
    ejemplo, destino = carpeta / ".env.example", carpeta / ".env"
    if ejemplo.exists() and not destino.exists():
        shutil.copy(ejemplo, destino)
        print(f"   Se creó {destino.relative_to(RAIZ)} a partir de .env.example")


def preparar_backend():
    if sys.version_info < (3, 12):
        sys.exit("Se necesita Python 3.12 o superior.")

    listo = VENV / ".entorno-listo"
    if not listo.exists():
        if VENV.exists():
            paso("El entorno virtual quedó incompleto la vez anterior; se vuelve a crear")
            shutil.rmtree(VENV, ignore_errors=True)
        paso(f"Creando el entorno virtual en {VENV}")
        if subprocess.run([sys.executable, "-m", "venv", str(VENV)]).returncode != 0:
            shutil.rmtree(VENV, ignore_errors=True)
            mensaje = "\nError: no se pudo crear el entorno virtual."
            if os.name == "nt" and len(str(VENV)) > 120:
                mensaje += (
                    f"\nLa ruta de la carpeta es muy larga ({len(str(VENV))} caracteres) y Windows limita las rutas a 260."
                    "\nMueva el proyecto a una ruta corta (por ejemplo C:\\proyectos\\SIGOT) o defina SIGOT_VENV con una carpeta corta."
                )
            sys.exit(mensaje)
        listo.write_text("ok", encoding="utf-8")

    marca = VENV / ".requisitos-instalados"
    valor = huella(BACKEND / "requirements.txt", BACKEND / "requirements-dev.txt")
    if requiere_instalar(marca, valor):
        paso("Instalando dependencias del backend (solo la primera vez o si cambian)")
        ejecutar([PYTHON_VENV, "-m", "pip", "install", "--upgrade", "pip"], BACKEND)
        ejecutar([PYTHON_VENV, "-m", "pip", "install", "-r", "requirements-dev.txt"], BACKEND)
        marca.write_text(valor, encoding="utf-8")

    copiar_env(BACKEND)
    paso("Aplicando migraciones de la base de datos")
    ejecutar([PYTHON_VENV, "manage.py", "migrate", "--no-input"], BACKEND)
    paso("Creando el esquema turismo (modelo de Supabase) si aún no existe")
    ejecutar([PYTHON_VENV, "manage.py", "cargar_esquema", "--si-falta"], BACKEND)
    paso("Cargando datos de demostración (solo si la base está vacía)")
    ejecutar([PYTHON_VENV, "manage.py", "seed_demo", "--si-vacia"], BACKEND)


def preparar_frontend():
    npm = shutil.which("npm")
    if not npm:
        print("\nAviso: no se encontró Node.js (npm). Instálelo desde https://nodejs.org para ver el frontend.")
        return None
    copiar_env(FRONTEND)
    marca = FRONTEND / "node_modules" / ".instalado-sigot"
    valor = huella(FRONTEND / "package.json", FRONTEND / "package-lock.json")
    if requiere_instalar(marca, valor):
        paso("Instalando dependencias del frontend (npm ci)")
        ejecutar([npm, "ci"], FRONTEND)
        marca.write_text(valor, encoding="utf-8")
    return npm


def arrancar(con_frontend, puerto):
    procesos = []
    paso(f"API Django en http://localhost:{puerto}  (documentación: http://localhost:{puerto}/api/docs/)")
    procesos.append(subprocess.Popen([str(PYTHON_VENV), "manage.py", "runserver", str(puerto)], cwd=BACKEND))

    npm = preparar_frontend() if con_frontend else None
    if npm:
        paso("Frontend React en http://localhost:5173")
        procesos.append(subprocess.Popen([npm, "run", "dev"], cwd=FRONTEND))

    print("\nUsuarios de prueba: ver la tabla 'Usuarios de demostración' del README.")
    print("Presione Ctrl+C para detener todo.\n", flush=True)
    try:
        while all(p.poll() is None for p in procesos):
            time.sleep(1)
        print("\nUno de los servidores se detuvo; cerrando los demás.")
    except KeyboardInterrupt:
        print("\nDeteniendo SIGOT...")
    finally:
        for proceso in procesos:
            if proceso.poll() is None:
                proceso.terminate()
        for proceso in procesos:
            try:
                proceso.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proceso.kill()


def main():
    parser = argparse.ArgumentParser(description="Prepara y arranca SIGOT en local.")
    parser.add_argument("--solo-backend", action="store_true", help="arranca solo la API Django")
    parser.add_argument("--pruebas", action="store_true", help="corre las pruebas del backend y termina")
    parser.add_argument("--preparar", action="store_true", help="instala, migra y carga datos sin arrancar")
    parser.add_argument("--puerto", type=int, default=8000, help="puerto de la API (por defecto 8000)")
    args = parser.parse_args()

    preparar_backend()
    if args.pruebas:
        paso("Corriendo las pruebas automáticas del backend")
        ejecutar([PYTHON_VENV, "-m", "pytest"], BACKEND)
        return
    if args.preparar:
        if not args.solo_backend:
            preparar_frontend()
        paso("Listo. Ejecute 'python scripts/iniciar.py' para arrancar.")
        return
    arrancar(con_frontend=not args.solo_backend, puerto=args.puerto)


if __name__ == "__main__":
    main()
