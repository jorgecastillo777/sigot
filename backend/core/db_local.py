"""PostgreSQL portátil para desarrollo y pruebas (solo si DATABASE_URL está vacío).

pgserver trae un PostgreSQL completo dentro de un paquete de Python: no hay que instalar nada más.
Los datos quedan en backend/.pgdata. En producción se usa Supabase y este archivo no interviene.
"""

import shutil
from pathlib import Path


def _instalar_zonas_horarias(pgserver):
    """En Windows, pgserver no incluye la base de zonas horarias de PostgreSQL (America/Bogota, UTC...).
    Se copia la del paquete tzdata de Python, que usa el mismo formato de archivos."""
    destino = Path(pgserver.__file__).parent / "pginstall" / "share" / "postgresql" / "timezone"
    if destino.exists():
        return
    import tzdata

    shutil.copytree(
        Path(tzdata.__file__).parent / "zoneinfo", destino, ignore=shutil.ignore_patterns("*.py", "__pycache__")
    )


def url_postgres_local(base_dir: Path) -> str:
    try:
        import pgserver
    except ImportError as exc:  # en producción no está instalado
        raise RuntimeError(
            "Defina DATABASE_URL (Supabase) o instale las dependencias de desarrollo: "
            "pip install -r requirements-dev.txt"
        ) from exc
    _instalar_zonas_horarias(pgserver)
    servidor = pgserver.get_server(base_dir / ".pgdata", cleanup_mode=None)
    return servidor.get_uri()
