# Roles y equipo

> Complete los nombres y usuarios de GitHub. Las responsabilidades y evidencias ya están definidas.

| Rol | Nombre | Usuario de GitHub |
|---|---|---|
| Product Owner | [nombre] | [@usuario] |
| Scrum Master | [nombre] | [@usuario] |
| Desarrollador(a) | [nombre] | [@usuario] |
| Desarrollador(a) | [nombre] | [@usuario] |

## Product Owner (PO)
**Responsabilidad:** maximizar el valor del producto para los operadores turísticos del Valle del Cauca.

| Qué hace | Evidencia |
|---|---|
| Mantiene y prioriza el Product Backlog (MoSCoW) | `docs/BACKLOG_FINAL_SIGOT.md`, etiquetas `prioridad: *` en los issues |
| Escribe historias con criterios de aceptación | Issues con la plantilla *Historia de usuario* |
| Define el objetivo de cada sprint | Descripción de cada milestone y sección 1 de cada acta |
| Acepta o rechaza el incremento | Sección 3 (revisión) de cada acta; issues cerrados como *completed* |
| Representa al cliente (formatos FRM-POR-MV-02 y FT-TN-MV-01 de Madrevieja Videles) | Formularios replicados en el panel, HU-14.10 y HU-14.11 |

## Scrum Master (SM)
**Responsabilidad:** que el equipo aplique Scrum y elimine impedimentos.

| Qué hace | Evidencia |
|---|---|
| Facilita las ceremonias | Actas de planeación, dailies, revisión y retrospectiva (`docs/scrum/actas/`) |
| Gestiona el tablero de GitHub Projects | Vistas *Tablero*, *Por sprint* y *Roadmap*; milestones con fechas |
| Rinde cuentas del avance | Gráficos de *Insights* del proyecto (burn up) y porcentaje de cada milestone |
| Elimina impedimentos | Etiqueta `estado: bloqueado` y columna de impedimentos del registro diario |
| Cuida la calidad del proceso | Pipeline CI/CD en verde, rama `main` protegida, plantillas de PR |

## Equipo de desarrollo
**Responsabilidad:** construir el incremento que cumple la Definición de Hecho.

| Qué hace | Evidencia |
|---|---|
| Estima y se compromete en la planeación | Puntos en cada issue |
| Desarrolla en ramas y abre pull requests | Historial de PR con la plantilla y revisiones |
| Escribe pruebas y respeta el linter | `backend/tests/`, `frontend/src/__tests__/`, ejecuciones de GitHub Actions |
| Mantiene el entorno reproducible | `docker-compose.yml`, `Dockerfile` |
