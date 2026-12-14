# DevOps en SIGOT: evidencia por criterio de evaluación

| Criterio (peso) | Dónde está | Cómo se demuestra |
|---|---|---|
| **Repositorio en GitHub** (5 %) | Raíz del repositorio: `backend/`, `frontend/`, `docs/`, `scripts/`, `.github/`, `docker-compose.yml`, `render.yaml`, `README.md` | Historial de commits, ramas `main`/`develop`, pull requests con plantilla |
| **Docker y Docker Compose en Linux/WSL** (20 %) | `docker-compose.yml` (desarrollo), `docker-compose.prod.yml` (producción), `backend/Dockerfile`, `frontend/Dockerfile`, `backend/docker/entrypoint.sh` | `docker compose up --build` levanta PostgreSQL + API + frontend; el job **Docker Compose** del pipeline los construye, espera los healthchecks y prueba la API y el sitio dentro de los contenedores |
| **GitHub Projects** (5 %) | `.github/workflows/gestion-proyecto.yml`, `.github/proyecto/backlog.json`, `.github/ISSUE_TEMPLATE/`, `docs/scrum/` | Tablero con sprints (milestones), épicas, historias como sub-issues, etiquetas y responsables ([guía](scrum/GITHUB_PROJECTS.md)) |
| **CI/CD con GitHub Actions** (15 %) | `.github/workflows/ci-cd.yml` | Cada push/PR: linter → pruebas → Docker; en `main`: GHCR → Render → verificación de salud. Reportes como artefactos y resumen en la ejecución |
| **Linter** (10 %) | `backend/ruff.toml` (Ruff) y `frontend/eslint.config.js` (ESLint 9) | Jobs *Linter backend* y *Linter frontend*; los errores se anotan en el PR |
| **Pruebas automáticas** (15 %) | `backend/tests/` (pytest + pytest-django + pytest-cov) y `frontend/src/__tests__/` (Vitest) | 110 pruebas del backend sobre PostgreSQL real (91 % de cobertura) y 15 del frontend; reportes JUnit y de cobertura descargables |
| **Despliegue en GHCR** (10 %) | Job *Publicar imágenes en GHCR* | Paquetes `ghcr.io/jorgecastillo777/sigot-api` y `sigot-web` con etiquetas `latest` y `sha-<commit>` (pestaña **Packages** del repositorio) |
| **Producción en Render** (20 %) | `render.yaml` y job *Desplegar en Render* | `sigot-api` corre la imagen de GHCR; `sigot-web` es el sitio estático; el pipeline dispara los deploy hooks y verifica `/api/health/` |

## Arquitectura del pipeline

```
push / pull request
  ├─ Linter backend (Ruff) ──► Pruebas backend (pytest + PostgreSQL 16 como servicio)
  ├─ Linter frontend (ESLint) ─► Pruebas y build frontend (Vitest + Vite)
  └──────────────► Docker Compose: construir imágenes, levantar db+api+web, probar con curl y pytest en el contenedor
                         │ (solo push a main)
                         ▼
                   Publicar en GHCR (sigot-api, sigot-web) ──► Desplegar en Render (deploy hooks) ──► /api/health/ = ok
```

## Comandos

| Tarea | Docker (Linux/WSL) | Sin Docker (Windows) |
|---|---|---|
| Levantar todo | `docker compose up --build` | `python scripts/iniciar.py` |
| Pruebas backend | `docker compose exec backend pytest` | `cd backend; .venv\Scripts\python -m pytest` |
| Linter backend | `docker compose exec backend ruff check .` | `cd backend; .venv\Scripts\python -m ruff check .` |
| Pruebas y linter frontend | `docker compose exec frontend npm test` / `npm run lint` | `cd frontend; npm test; npm run lint` |
| Entorno tipo producción | `docker compose -f docker-compose.prod.yml up --build` | — |
| Apagar y borrar datos | `docker compose down -v` | — |

## Secretos y variables del repositorio (Settings → Secrets and variables → Actions)

| Nombre | Tipo | Valor |
|---|---|---|
| `RENDER_DEPLOY_HOOK_API` | Secret | Render → `sigot-api` → Settings → Deploy Hook |
| `RENDER_DEPLOY_HOOK_WEB` | Secret | Render → `sigot-web` → Settings → Deploy Hook |
| `API_URL` | Variable | `https://sigot-api-llw9.onrender.com` (o la URL real) |
| `WEB_URL` | Variable | `https://sigot-web.onrender.com` (o la URL real) |

`GITHUB_TOKEN` (automático) publica en GHCR; no hay que crear otra clave.

## Instalar Docker en Windows con WSL

1. PowerShell como administrador: `wsl --install` y reinicie (instala Ubuntu).
2. Instale **Docker Desktop** y active *Use the WSL 2 based engine* y la integración con Ubuntu.
3. Abra Ubuntu, clone el repositorio dentro de Linux (`~/sigot`) y ejecute `docker compose up --build`.
