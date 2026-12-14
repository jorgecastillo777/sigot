# Gestión del proyecto en GitHub Projects

Todo el backlog se carga en GitHub con un clic y luego se organiza en un tablero.

## 1. Crear etiquetas, sprints, épicas e historias (automático)

1. Suba el proyecto a GitHub (ver [`GUIA_DESPLIEGUE.md`](../GUIA_DESPLIEGUE.md), paso 0).
2. En el repositorio: **Actions → Gestión del proyecto → Run workflow**.
3. Escriba la **fecha de inicio** del Sprint 0, la **duración** de los sprints, la **fecha de entrega** (ningún sprint la supera) y, si quiere, el **usuario** a asignar. En SIGOT: inicio `2026-12-05`, 2 días, entrega `2026-12-17`.
4. Al terminar, el resumen de la ejecución muestra lo creado:

| Elemento en GitHub | Qué se crea |
|---|---|
| **Labels** | `epica`, `historia de usuario`, `tarea`, `bug`, `documentacion`, `scrum`, `prioridad: alta/media/baja`, `area: backend/frontend/base de datos/devops/calidad/turismo`, `estado: bloqueado` |
| **Milestones** | 7 sprints (`Sprint 0 - …` a `Sprint 6 - …`) con objetivo, fecha de inicio y fecha de entrega |
| **Issues (épicas)** | 16 issues `[ÉPICA N] …` con la tabla de sus historias |
| **Sub-issues** | 105 historias `HU-xx.y …` enlazadas a su épica, con criterios, prioridad, puntos y sprint |

Las historias ya terminadas se cierran como *completed* (casilla *cerrar terminadas*); quedan abiertas las de DevOps
que dependen del despliegue. Puede ejecutarlo de nuevo: no duplica nada.

## 2. Crear el tablero (GitHub Projects)

1. En su perfil u organización: **Projects → New project → Board**. Nombre: `SIGOT - Scrum`.
2. **Settings → Fields**: agregue
   - `Sprint` de tipo **Iteration** (2 semanas, mismas fechas de los milestones);
   - `Puntos` de tipo **Number**;
   - en `Status` deje las columnas: `Backlog`, `Por hacer`, `En progreso`, `En revisión`, `Hecho`.
3. **Workflows** del proyecto (ícono ⋯ → Workflows): active
   - *Auto-add to project*: filtro `is:issue,pr repo:jorgecastillo777/sigot` (agrega todos los issues);
   - *Item closed* → `Hecho`; *Pull request merged* → `Hecho`; *Item reopened* → `En progreso`.
4. En el repositorio: **Projects → Link a project** y elija `SIGOT - Scrum`.

## 3. Vistas recomendadas (evidencia para la evaluación)

| Vista | Tipo | Configuración | Muestra |
|---|---|---|---|
| Tablero del sprint | Board | Filtro `sprint:@current`, columnas por `Status` | Avance diario del sprint |
| Backlog por sprint | Table | Agrupar por `Milestone`, columnas `Labels`, `Assignees`, `Puntos` | Planeación y responsables |
| Épicas | Table | Filtro `label:epica`, mostrar *Sub-issues progress* | Avance de cada épica |
| Roadmap | Roadmap | Fechas por `Sprint` | Cronograma de los 7 sprints |
| Burn up | Insights | Gráfico *Burn up* por `Sprint` | Rendición de cuentas del Scrum Master |

## 4. Trabajo diario

1. Tome un issue del sprint actual, asígneselo y muévalo a **En progreso**.
2. Cree la rama desde `develop`: `feature/HU-15.1-docker`.
3. Abra un pull request con la plantilla y `Cierra #N`; el pipeline debe quedar en verde.
4. Otro integrante revisa y aprueba; al fusionar, el issue se cierra y pasa a **Hecho**.
5. Las tareas técnicas se crean con la plantilla *Tarea técnica* y se agregan como **sub-issue** de la historia.

## 5. Proteger las ramas

**Settings → Branches → Add rule** para `main` (y `develop`):
- *Require a pull request before merging* (1 aprobación);
- *Require status checks to pass*: `Linter backend (Ruff)`, `Linter frontend (ESLint)`,
  `Pruebas backend (pytest + PostgreSQL)`, `Pruebas y build frontend (Vitest + Vite)`, `Docker Compose (construir y probar contenedores)`.
