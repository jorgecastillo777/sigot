# Preguntas técnicas para la exposición de SIGOT

Preguntas probables del profesor según la rúbrica, con respuestas cortas y dónde mostrar la evidencia.

| Criterio de la rúbrica | Peso |
|---|---|
| Docker + Docker Compose | 20 % |
| Despliegue en Render | 20 % |
| CI/CD con GitHub Actions | 15 % |
| Pruebas automáticas | 15 % |
| Linter | 10 % |
| Publicación en GHCR | 10 % |
| Repositorio en GitHub | 5 % |
| GitHub Projects | 5 % |

---

## 1. Arquitectura general

**¿Qué tecnologías usaron y por qué?**
Backend en **Django 5.2 + Django REST Framework** (API REST), frontend en **React + Vite**, base de datos **PostgreSQL** (Supabase en producción). Django trae ORM, autenticación, administración y seguridad listos; React permite una interfaz rápida por componentes; PostgreSQL es robusto y relacional.

**¿Cómo se comunican el frontend y el backend?**
Por HTTP con JSON. El frontend llama a la API en `/api/v1/...`; la dirección de la API se fija al compilar con la variable `VITE_API_URL`.

**¿Qué es una API REST?**
Una interfaz donde cada recurso (destinos, paquetes, reservas) tiene una URL y se manipula con los métodos HTTP: `GET` leer, `POST` crear, `PUT/PATCH` actualizar, `DELETE` borrar.

**¿Cómo se autentican los usuarios?**
Con **JWT** (JSON Web Token): al iniciar sesión en `/api/v1/auth/login/` la API entrega un token `access` (dura 30 minutos) y un `refresh` (1 día, con rotación). El frontend envía `Authorization: Bearer <token>` en cada petición.

**¿Cómo controlan qué puede hacer cada usuario?**
Por **roles** (administrador, operador, cliente). Cada rol tiene permisos; la clase `PermisoPorRol` revisa el permiso en cada petición y, además, que un operador solo modifique sus propios registros.

**¿Dónde está la documentación de la API?**
En Swagger: https://sigot-api-llw9.onrender.com/api/docs/ (generada automáticamente con drf-spectacular, estándar OpenAPI 3).

**¿El proyecto es orientado a objetos?**
Sí, el backend: cada entidad es una clase (`Destino`, `Paquete`, `Reserva`); hay herencia (`ModeloBase`, `ImagenBase`), polimorfismo (`has_permission()` en cada clase de permiso), encapsulamiento (`usuario.tiene_permiso()`) y mixins.

**¿Qué es un ORM?**
Una capa que traduce clases de Python a tablas SQL: se escribe `Destino.objects.filter(...)` en vez de SQL a mano, y evita inyección SQL.

**¿Qué son las migraciones?**
Archivos que registran los cambios del modelo de datos para aplicarlos a la base de forma ordenada y repetible (`python manage.py migrate`).

---

## 2. Docker y Docker Compose (20 %)

**¿Qué es Docker?**
Una herramienta que empaqueta la aplicación con todo lo que necesita en un **contenedor**, para que corra igual en cualquier máquina.

**¿Diferencia entre imagen y contenedor?**
La imagen es la plantilla (solo lectura); el contenedor es una imagen en ejecución. De una imagen se pueden crear muchos contenedores.

**¿Diferencia entre Docker y una máquina virtual?**
La máquina virtual incluye un sistema operativo completo; el contenedor comparte el núcleo del sistema anfitrión, por eso es mucho más liviano y arranca en segundos.

**¿Qué es un Dockerfile?**
La receta para construir una imagen: imagen base (`FROM`), archivos a copiar (`COPY`), comandos (`RUN`), puerto (`EXPOSE`) y comando de arranque (`CMD`/`ENTRYPOINT`). SIGOT tiene `backend/Dockerfile` y `frontend/Dockerfile`.

**¿Qué es un build multi-stage?**
Un Dockerfile con varias etapas. En la API: `base` (dependencias), `dev` (+ pytest y ruff) y `prod` (imagen final). En el frontend: `dev` (Vite), `build` (compila React) y `prod` (Nginx con los archivos compilados). La imagen final no lleva herramientas innecesarias: más pequeña y segura.

**¿Qué es Docker Compose?**
Un archivo YAML que define y levanta varios contenedores a la vez. `docker-compose.yml` crea `db` (PostgreSQL 16), `backend` (Django) y `frontend` (React) con un solo comando: `docker compose up --build`.

**¿Cómo se comunican los contenedores?**
Compose crea una red interna; cada servicio se alcanza por su nombre. El backend se conecta a `postgres://sigot:sigot@db:5432/sigot` (el host es `db`).

**¿Cómo garantizan el orden de arranque?**
Con **healthchecks** y `depends_on: condition: service_healthy`: el backend espera a que PostgreSQL responda `pg_isready`; el frontend espera a que la API responda en `/api/health/`.

**¿Qué es un volumen y para qué lo usan?**
Almacenamiento que sobrevive al contenedor. `pgdata` guarda los datos de PostgreSQL; si se borra el contenedor, los datos siguen.

**¿Qué hace el `entrypoint.sh`?**
Al arrancar la API: espera a la base de datos, aplica migraciones, crea el esquema `turismo` si falta y carga datos demo si la base está vacía.

**¿Por qué la imagen de producción usa un usuario `sigot`?**
Por seguridad: el proceso no corre como `root`; si alguien vulnera la aplicación, tiene menos privilegios.

**¿Qué servidor usa la API en producción?**
**Gunicorn** (servidor WSGI, 2 workers × 2 hilos). El `runserver` de Django es solo para desarrollo.

**¿Y el frontend en producción?**
**Nginx** sirviendo los archivos estáticos compilados por Vite.

**¿Por qué dos archivos de Compose?**
`docker-compose.yml` es para desarrollo (recarga automática al editar). `docker-compose.prod.yml` usa las imágenes finales, las mismas que se publican en GHCR.

**Comandos clave:**
`docker compose up --build -d` · `docker compose ps` · `docker compose logs backend` · `docker compose exec backend pytest` · `docker compose down`

> Evidencia: `Dockerfile`s, `docker-compose.yml`, job *Docker Compose* en Actions, Docker Desktop → Containers. Guía completa: `docs/GUIA_DOCKER.md`.

---

## 3. CI/CD con GitHub Actions (15 %)

**¿Qué es CI/CD?**
**Integración continua**: cada cambio se revisa y prueba automáticamente. **Despliegue continuo**: si todo pasa, se publica en producción sin pasos manuales.

**¿Qué hace su pipeline?** (`.github/workflows/ci-cd.yml`)
1. **Linter backend** (Ruff) y **linter frontend** (ESLint).
2. **Pruebas backend** (pytest con un PostgreSQL de servicio) y **pruebas + build frontend** (Vitest + Vite).
3. **Docker Compose**: construye los 3 contenedores y verifica que respondan.
4. **Publicar en GHCR** las imágenes `sigot-api` y `sigot-web` (solo en `main`).
5. **Desplegar en Render** mediante *deploy hooks*.
6. **Verificar salud**: consulta `/api/health/` hasta que responda `"database": "ok"`.

**¿Cuándo se ejecuta?**
En cada `push` y `pull request` a `main` o `develop`, y manualmente (`workflow_dispatch`). La publicación y el despliegue solo ocurren en `main`.

**¿Qué pasa si una prueba falla?**
El pipeline se detiene: no se publica la imagen ni se despliega. Además, la rama `main` está protegida y no deja unir un pull request si los checks no están en verde.

**¿Cómo guardan las claves (deploy hooks)?**
Como **secretos** del repositorio (`RENDER_DEPLOY_HOOK_API`, `RENDER_DEPLOY_HOOK_WEB`); nunca están en el código. Para GHCR se usa el `GITHUB_TOKEN` automático.

**¿Qué es un job, un step y un runner?**
*Job*: grupo de pasos que corre en una máquina. *Step*: un comando o acción. *Runner*: la máquina temporal de GitHub (Ubuntu) donde corre el job.

**¿Qué es `needs`?**
Define dependencias entre jobs: por ejemplo, publicar en GHCR necesita que el job de Docker haya pasado.

**¿Tienen otros workflows?**
`gestion-proyecto.yml` crea automáticamente etiquetas, sprints (milestones), épicas e historias como issues a partir del backlog.

> Evidencia: pestaña **Actions** → última ejecución de *CI/CD* con los 8 jobs en verde.

---

## 4. Pruebas automáticas (15 %)

**¿Qué pruebas tienen?**
- **Backend**: 98 pruebas con **pytest + pytest-django**, cobertura del **90 %** (pytest-cov).
- **Frontend**: 15 pruebas con **Vitest** + Testing Library.

**¿Qué prueban?**
Autenticación y JWT, permisos por rol, CRUD de destinos, paquetes y reservas, validaciones de formularios, reglas de negocio (cupos, estados de reserva), módulos de turismo y salud de la API.

**¿Qué es la cobertura?**
El porcentaje de líneas de código que se ejecutan durante las pruebas. 90 % significa que casi todo el código está probado.

**¿Diferencia entre prueba unitaria y de integración?**
Unitaria: prueba una pieza aislada (una función, un serializador). Integración: prueba varias piezas juntas (una petición HTTP real a la API que guarda en la base de datos). La mayoría de las de SIGOT son de integración sobre la API.

**¿Con qué base de datos corren las pruebas en el CI?**
Con un **PostgreSQL real** levantado como servicio del job, igual que en producción.

**¿Cómo se ejecutan?**
Local: `pytest --cov` en `backend` y `npm test` en `frontend`. En Docker: `docker compose exec backend pytest`.

> Evidencia: job *Pruebas backend* en Actions (resultado y porcentaje de cobertura), carpeta `backend/tests`.

---

## 5. Linter (10 %)

**¿Qué es un linter?**
Una herramienta que revisa el código sin ejecutarlo y detecta errores, malas prácticas y problemas de estilo.

**¿Cuáles usan?**
- **Ruff** (Python), configurado en `backend/ruff.toml`: reglas de estilo (E/W), errores reales (F), orden de imports (I), posibles bugs (B), sintaxis moderna (UP), reglas de Django (DJ) y simplificaciones (SIM). Línea máxima de 120 caracteres.
- **ESLint 9** (JavaScript/React), configurado en `frontend/eslint.config.js`.

**¿Por qué Ruff?**
Es muy rápido (escrito en Rust) y reemplaza a varias herramientas (flake8, isort, pyupgrade) en una sola; también formatea el código (`ruff format`).

**¿Qué pasa si el linter encuentra errores?**
El pipeline falla en el primer paso y no continúa.

**¿Por qué ignoran algunas reglas?**
`DJ001` y `DJ008` no aplican a los modelos del esquema `turismo`, que reflejan tablas ya existentes en Supabase (modelos no gestionados).

> Evidencia: jobs *Linter backend (Ruff)* y *Linter frontend (ESLint)* en Actions.

---

## 6. GHCR (10 %)

**¿Qué es GHCR?**
**GitHub Container Registry**: el registro de imágenes Docker de GitHub, como un "Docker Hub" integrado al repositorio.

**¿Qué publican?**
`ghcr.io/jorgecastillo777/sigot-api` y `ghcr.io/jorgecastillo777/sigot-web`.

**¿Con qué etiquetas (tags)?**
`latest` (la más reciente) y `sha-xxxxxxx` (el commit exacto). Render despliega la del commit exacto, así se sabe qué versión está en producción y se puede volver a una anterior.

**¿Cómo se autentica el pipeline en GHCR?**
Con el `GITHUB_TOKEN` automático y el permiso `packages: write` del job; no hay contraseñas en el código.

**¿Por qué publicar imágenes y no compilar en Render?**
Se despliega exactamente la imagen que pasó las pruebas: lo probado es lo que llega a producción.

> Evidencia: repositorio → **Packages** (lado derecho).

---

## 7. Despliegue en Render (20 %)

**¿Qué servicios tienen en Render?**
- `sigot-api-llw9`: **Web Service** que ejecuta la imagen Docker de GHCR (región Virginia).
- `sigot-web`: **Static Site** con el React compilado.
- La base de datos está en **Supabase** (PostgreSQL administrado).

**¿Cuáles son las URL?**
Sitio: https://sigot-web.onrender.com · API: https://sigot-api-llw9.onrender.com/api/docs/ · Salud: `/api/health/`

**¿Cómo se despliega automáticamente?**
Al llegar un cambio a `main`, el pipeline publica la imagen y llama al **deploy hook** de Render con la etiqueta exacta; Render descarga la imagen y reinicia el servicio.

**¿Cómo configuran la aplicación en producción?**
Con **variables de entorno** en Render: `DATABASE_URL`, `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `DEMO_PASSWORD`; en el frontend, `VITE_API_URL`. Nada sensible está en el código.

**¿Qué es `render.yaml`?**
Un *Blueprint*: infraestructura como código. Describe los servicios de Render en un archivo del repositorio.

**¿Por qué la primera carga tarda?**
El plan gratuito "duerme" el servicio tras 15 minutos sin uso; la primera petición lo despierta (unos 50 segundos).

**¿Qué es CORS?**
Una protección del navegador: la API solo acepta peticiones desde los dominios permitidos (`CORS_ALLOWED_ORIGINS`), en este caso el del frontend.

**¿Cómo saben que producción está bien?**
El endpoint `/api/health/` responde `{"status": "ok", "database": "ok"}`; el pipeline lo verifica tras cada despliegue.

> Evidencia: abrir el sitio y Swagger en vivo; Render → servicio → **Events**/**Logs**; GitHub → **Deployments → produccion**.

---

## 8. Repositorio y GitHub Projects (5 % + 5 %)

**¿Cómo organizaron el repositorio?**
`backend/` (Django), `frontend/` (React), `docs/` (documentación y Scrum), `.github/` (workflows, plantillas de issues, backlog), archivos de Docker y `render.yaml` en la raíz.

**¿Cómo protegen la rama principal?**
`main` exige pull request con 1 aprobación y los 5 checks en verde (2 linters, 2 de pruebas y Docker Compose); no permite *force push* ni borrarla.

**¿Qué convención usan para los commits?**
*Conventional Commits*: `feat:`, `fix:`, `docs:`, `ci:`, etc.

**¿Cómo usaron GitHub Projects?**
Tablero **SIGOT - Scrum** con vistas Tablero (Todo / In Progress / Done), Backlog (agrupado por sprint) y Roadmap; campo de iteración *Sprint 0–6*; cada historia de usuario es un issue con etiquetas, épica (sub-issues), sprint (milestone) y responsable.

---

## 9. Scrum

**¿Cuáles son los roles?**
Product Owner (prioriza el backlog), Scrum Master (facilita las ceremonias y quita impedimentos) y equipo de desarrollo.

**¿Cuántos sprints hicieron y de cuánto?**
7 sprints (0 al 6) de 2 días, del 5 al 17 de diciembre.

**¿Qué es una historia de usuario?**
Un requisito desde el punto de vista del usuario: *"Como [rol] quiero [acción] para [beneficio]"*, con criterios de aceptación y puntos de esfuerzo.

**¿Qué es la Definición de Hecho (DoD)?**
Las condiciones para dar una historia por terminada: API con permisos y validaciones, prueba automática, pantalla funcional, pasa linter y pruebas en Actions, imagen en GHCR y desplegado en Render.

**¿Cuáles son las ceremonias?**
Sprint Planning, Daily, Sprint Review y Retrospectiva.

**¿Por qué el chatbot no está?**
Decisión del Product Owner: se retiró del alcance; sus historias quedaron como descartadas (cerradas como *not planned*), lo que refleja un cambio de alcance real en Scrum.

---

## 10. Seguridad (preguntas transversales)

- **Contraseñas**: Django las guarda cifradas con PBKDF2 (hash con sal), nunca en texto plano.
- **Secretos**: en variables de entorno y secretos de GitHub, no en el código.
- **Inyección SQL**: el ORM usa consultas parametrizadas.
- **Límite de intentos**: el login tiene *throttling* (10 intentos por minuto).
- **HTTPS**: Render lo da por defecto; `DEBUG=False` en producción.
- **Contenedor**: la imagen de producción no corre como `root`.
- **Datos personales**: los usuarios aceptan el tratamiento de datos (Ley 1581 de 2012) al registrarse.
