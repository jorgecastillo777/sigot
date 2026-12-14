# Gestión Scrum de SIGOT

Marco de trabajo del equipo y dónde está cada evidencia.

| Documento | Contenido |
|---|---|
| [`ROLES_Y_EQUIPO.md`](ROLES_Y_EQUIPO.md) | Product Owner, Scrum Master y equipo de desarrollo; responsabilidades y evidencias de cada rol |
| [`PLAN_DE_SPRINTS.md`](PLAN_DE_SPRINTS.md) | 7 sprints con objetivo, historias, puntos y estado (generado desde el backlog) |
| [`actas/SPRINT_N.md`](actas/) | Por sprint: planeación, dailies, revisión, retrospectiva y acuerdos |
| [`REGISTRO_REUNIONES.md`](REGISTRO_REUNIONES.md) | Reuniones fuera de las ceremonias (con el docente, de refinamiento, técnicas) |
| [`GITHUB_PROJECTS.md`](GITHUB_PROJECTS.md) | Cómo se crea y usa el tablero: issues, sub-issues, milestones, etiquetas y vistas |
| [`../BACKLOG_FINAL_SIGOT.md`](../BACKLOG_FINAL_SIGOT.md) | Product Backlog: 16 épicas y 105 historias con criterios y puntos |

## Ceremonias

| Ceremonia | Cuándo | Duración | Quién | Salida |
|---|---|---|---|---|
| Sprint Planning | Primer día del sprint | 1 h | Todo el equipo | Objetivo y backlog del sprint (milestone con sus issues) |
| Daily Scrum | Cada día hábil (o 3 por semana) | 15 min | Equipo de desarrollo + SM | Fila en el registro diario del acta |
| Refinamiento | A mitad del sprint | 30 min | PO + equipo | Historias listas (criterios y puntos) |
| Sprint Review | Último día | 45 min | Equipo + PO (+ docente) | Incremento aceptado, demo sobre la URL de Render |
| Retrospectiva | Después de la revisión | 30 min | Equipo + SM | Acciones de mejora con responsable |

## Definición de listo (DoR)
Historia con rol, objetivo y beneficio; criterios de aceptación verificables; estimada en puntos; sin dependencias bloqueantes.

## Definición de hecho (DoD)
1. Código en una rama `feature/HU-xx.y-descripcion` integrado a `develop` por pull request revisado.
2. Linter (Ruff y ESLint) y pruebas (pytest y Vitest) en verde en GitHub Actions.
3. Funciona dentro de Docker Compose.
4. Validación en frontend y API; sin botones sin funcionalidad.
5. Documentación actualizada; el issue se cierra desde el PR (`Cierra #N`).
6. Al pasar a `main`: imagen publicada en GHCR y desplegada en Render.

## Flujo de ramas (Git Flow simplificado)

```
feature/HU-15.1-docker ──PR──► develop ──PR (fin de sprint)──► main ──► GHCR ──► Render
```

- `main`: producción. Protegida: solo por pull request con el pipeline en verde.
- `develop`: integración del sprint. El pipeline ejecuta linter, pruebas y Docker (sin desplegar).
- Commits con mensaje en presente que referencien el issue: `feat(turismo): ficha técnica FT-TN-MV-01 (#42)`.
