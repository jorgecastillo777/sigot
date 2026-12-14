"""Convierte docs/BACKLOG_FINAL_SIGOT.md en .github/proyecto/backlog.json.

El workflow "Gestión del proyecto" (.github/workflows/gestion-proyecto.yml) lee ese JSON y crea en
GitHub las etiquetas, los sprints (milestones), las épicas y las historias de usuario como sub-issues.
Uso:  python scripts/generar_backlog_github.py   (vuelva a ejecutarlo si cambia el backlog)
"""

import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BACKLOG = RAIZ / "docs" / "BACKLOG_FINAL_SIGOT.md"
SALIDA = RAIZ / ".github" / "proyecto" / "backlog.json"

# Sprint de cada épica (número de épica -> sprint)
SPRINTS = [
    {
        "numero": 0,
        "titulo": "Sprint 0 - Análisis, diseño e infraestructura",
        "epicas": [0, 13],
        "objetivo": "Repositorio, entornos, modelo de datos en Supabase y base de calidad.",
    },
    {
        "numero": 1,
        "titulo": "Sprint 1 - Usuarios, destinos y servicios",
        "epicas": [1, 2, 3],
        "objetivo": "Registro, roles y permisos; catálogo de destinos del Valle del Cauca, hoteles y actividades.",
    },
    {
        "numero": 2,
        "titulo": "Sprint 2 - Paquetes, ofertas e itinerarios",
        "epicas": [4, 5, 6],
        "objetivo": "Paquetes con salidas, ofertas vigentes e itinerarios por día.",
    },
    {
        "numero": 3,
        "titulo": "Sprint 3 - Reservas, pagos y seguros",
        "epicas": [7, 8],
        "objetivo": "Reservas individuales y grupales, cotizaciones, pagos Wompi y seguros de viajero.",
    },
    {
        "numero": 4,
        "titulo": "Sprint 4 - Capacitaciones y reportes",
        "epicas": [9, 10, 11],
        "objetivo": "Capacitaciones con asistencia y reportes PDF/Excel (el chatbot se retiró del alcance).",
    },
    {
        "numero": 5,
        "titulo": "Sprint 5 - Turismo de naturaleza e interfaz",
        "epicas": [14, 12],
        "objetivo": "Módulo Madrevieja Videles, formularios FRM-POR-MV-02 y FT-TN-MV-01, y experiencia de usuario.",
    },
    {
        "numero": 6,
        "titulo": "Sprint 6 - DevOps y despliegue",
        "epicas": [15],
        "objetivo": "Docker Compose, linters, CI/CD con GitHub Actions, GHCR, producción en Render y gestión Scrum.",
    },
]

AREA = {0: "devops", 13: "calidad", 15: "devops", 12: "frontend", 14: "turismo"}
PRIORIDAD = {"M": "prioridad: alta", "S": "prioridad: media", "C": "prioridad: baja", "W": "prioridad: baja"}
ESTADO = {"✅": "hecho", "🟡": "en-progreso", "⏳": "pendiente", "⛔": "descartado"}

ETIQUETAS = [
    {"name": "epica", "color": "5319e7", "description": "Agrupa historias de usuario de un módulo"},
    {"name": "historia de usuario", "color": "1d76db", "description": "Requisito desde el punto de vista del usuario"},
    {"name": "tarea", "color": "c5def5", "description": "Trabajo técnico dentro de una historia"},
    {"name": "bug", "color": "d73a4a", "description": "Algo no funciona"},
    {"name": "documentacion", "color": "0075ca", "description": "Documentación y actas"},
    {"name": "scrum", "color": "fbca04", "description": "Ceremonias, actas y gestión del sprint"},
    {"name": "prioridad: alta", "color": "b60205", "description": "MoSCoW: Must"},
    {"name": "prioridad: media", "color": "ff9f1c", "description": "MoSCoW: Should"},
    {"name": "prioridad: baja", "color": "c2e0c6", "description": "MoSCoW: Could / Won't"},
    {"name": "area: backend", "color": "0e8a16", "description": "Django REST"},
    {"name": "area: frontend", "color": "1abc9c", "description": "React + Vite"},
    {"name": "area: base de datos", "color": "006b75", "description": "PostgreSQL / Supabase"},
    {"name": "area: devops", "color": "000000", "description": "Docker, CI/CD, GHCR, Render"},
    {"name": "area: calidad", "color": "7057ff", "description": "Pruebas y linters"},
    {"name": "area: turismo", "color": "2e7d32", "description": "Turismo de naturaleza Valle del Cauca"},
    {"name": "estado: bloqueado", "color": "e99695", "description": "Depende de algo externo (cuentas, accesos)"},
]


def leer_backlog():
    epicas, actual = [], None
    for linea in BACKLOG.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^## ÉPICA (\d+) — (.+)$", linea)
        if m:
            actual = {"numero": int(m.group(1)), "titulo": m.group(2).strip(), "historias": []}
            epicas.append(actual)
            continue
        if linea.startswith("## ") and actual and not linea.startswith("## ÉPICA"):
            actual = None
        if actual and linea.startswith("| HU-"):
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
            codigo, historia, criterios, prio, pts, estado = celdas[:6]
            actual["historias"].append(
                {
                    "codigo": codigo,
                    "titulo": historia,
                    "criterios": criterios,
                    "prioridad": PRIORIDAD.get(prio, "prioridad: media"),
                    "puntos": int(pts) if pts.isdigit() else 0,
                    "estado": ESTADO.get(estado, "pendiente"),
                }
            )
    return epicas


def main():
    epicas = leer_backlog()
    por_epica = {n: s["numero"] for s in SPRINTS for n in s["epicas"]}
    for epica in epicas:
        epica["sprint"] = por_epica[epica["numero"]]
        area = AREA.get(epica["numero"], "backend")
        epica["etiquetas"] = [f"area: {area}"]
        if epica["numero"] in (0, 14):
            epica["etiquetas"].append("area: base de datos")
        if epica["numero"] == 15:
            epica["etiquetas"].append("scrum")
    datos = {"etiquetas": ETIQUETAS, "sprints": SPRINTS, "epicas": epicas}
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total = sum(len(e["historias"]) for e in epicas)
    print(f"{len(epicas)} épicas, {total} historias, {len(SPRINTS)} sprints -> {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
