# SIGOT · Sistema Integral de Gestión para Operadores Turísticos

![Python](https://img.shields.io/badge/Python-3.12-0077B5) ![Django](https://img.shields.io/badge/Django-REST-0C4B33) ![React](https://img.shields.io/badge/React-18-61DAFB) ![Vite](https://img.shields.io/badge/Vite-frontend-8E6CEF) ![DB](https://img.shields.io/badge/DB-PostgreSQL-336791) ![Infra](https://img.shields.io/badge/Infra-Supabase-3ECF8E) ![Docker](https://img.shields.io/badge/Docker-Compose-2496ED) ![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub_Actions-2088FF) ![Deploy](https://img.shields.io/badge/Deploy-GHCR_%2B_Render-46E3B7)

[![CI/CD](https://github.com/jorgecastillo777/sigot/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/jorgecastillo777/sigot/actions/workflows/ci-cd.yml)

Plataforma web con enfoque regional en el **Valle del Cauca** para que operadores turísticos publiquen destinos, paquetes, ofertas e itinerarios, y para que los viajeros reserven (individual o en grupo), contraten seguros y paguen en línea. Incluye reportes exportables a PDF/Excel, capacitaciones con control de asistencia, contacto directo por WhatsApp con cada operador y el módulo de **turismo de naturaleza Madrevieja Videles** (portafolio de prestadores y fichas técnicas de recorridos) sobre el modelo de base de datos v2 en Supabase.

## Equipo

| | Integrante | Rol Scrum | Tarea en el Sprint 6 |
|---|---|---|---|
| <img src="https://github.com/jorgecastillo777.png" width="40"> | [@jorgecastillo777](https://github.com/jorgecastillo777) | Product Owner y desarrollador líder | Backlog, revisión de PR, despliegue y release |
| <img src="https://github.com/montanovalentina-cyber.png" width="40"> | [@montanovalentina-cyber](https://github.com/montanovalentina-cyber) | Scrum Master | [#124](https://github.com/jorgecastillo777/sigot/issues/124) Ceremonias y acta del Sprint 6 |
| <img src="https://github.com/ivanandresruiz-ui.png" width="40"> | [@ivanandresruiz-ui](https://github.com/ivanandresruiz-ui) | Desarrollador / QA backend | [#122](https://github.com/jorgecastillo777/sigot/issues/122) Pruebas de la API en producción |
| <img src="https://github.com/valCodeX-404.png" width="40"> | [@valCodeX-404](https://github.com/valCodeX-404) | Desarrolladora / QA frontend | [#123](https://github.com/jorgecastillo777/sigot/issues/123) Pruebas del sitio con cada rol |

Roles y responsabilidades: [docs/scrum/ROLES_Y_EQUIPO.md](docs/scrum/ROLES_Y_EQUIPO.md) · Tablero: pestaña **Projects → SIGOT - Scrum**.

## Arquitectura

```
 Navegador ──► sigot-web (React + Vite + Tailwind, sitio estático en Render)
                   │  HTTPS + JSON (JWT)
                   ▼
              sigot-api (Django 5 + DRF, Gunicorn en Render, imagen Docker publicada en GHCR)
                   │
       ┌───────────┼──────────────┬──────────────┬──────────────┐
       ▼           ▼              ▼              ▼              ▼
  PostgreSQL   Cloudinary      Brevo (API)    Wompi (sandbox)  WhatsApp
  (Supabase)   (imágenes)      (correos)      (pagos)          (enlaces wa.me)
  esquema public: tablas de SIGOT · esquema turismo: modelo Madrevieja Videles (58 tablas)
```

| Capa | Tecnología |
|---|---|
| Frontend | React 18, Vite, React Router 7, Tailwind CSS 4, Axios, Recharts, Lucide |
| Backend | Python 3.12, Django 5.2, DRF, SimpleJWT, django-filter, drf-spectacular (Swagger) |
| Base de datos | PostgreSQL en Supabase (en local, PostgreSQL portátil con `pgserver`, sin instalar nada) |
| Reportes | ReportLab (PDF) y openpyxl (Excel) |
| Contenedores | Docker multi-etapa (`backend/Dockerfile`, `frontend/Dockerfile`) y Docker Compose (`docker-compose.yml` desarrollo, `docker-compose.prod.yml` producción) |
| Despliegue | Imágenes en GHCR · API y frontend en Render (`render.yaml`) · Base de datos en Supabase |
| Calidad | Linters Ruff y ESLint · 98 pruebas pytest sobre PostgreSQL (90 % de cobertura) y 15 pruebas Vitest · CI/CD con GitHub Actions |
| Gestión | Scrum en GitHub Projects: sprints (milestones), épicas e historias (issues y sub-issues), etiquetas y actas (`docs/scrum/`) |

## Estructura del repositorio

```
sigot/
├─ backend/                # API Django
│  ├─ apps/                # dominios: usuarios, destinos, paquetes, servicios, ofertas, itinerarios,
│  │                       # reservas, seguros, pagos, capacitaciones, reportes, turismo
│  │                       # y comun (utilidades compartidas, permisos, PDF, correo, seed_demo)
│  ├─ core/                # settings, urls, wsgi (+ PostgreSQL local para desarrollo)
│  ├─ scripts/             # tareas/ops: build.sh (Render), script SQL del esquema turismo (Supabase) y territorio del Valle del Cauca
│  ├─ tests/               # pruebas automáticas (pytest)
│  ├─ .env.example         # plantilla backend
│  └─ requirements.txt
├─ frontend/               # UI React/Vite
│  ├─ src/                 # componentes, rutas (pages/), servicios (api/)
│  │  ├─ pages/turismo/    # sitio público: portafolio de recorridos, ficha y cotizador
│  │  └─ pages/panel/turismo/  # panel: prestadores, recorridos, ficha técnica, catálogos
│  └─ package.json
├─ docs/                   # backlog, casos de uso, manual, API, despliegue, DevOps
│  └─ scrum/               # roles, plan de sprints, actas y guía de GitHub Projects
├─ scripts/                # iniciar.py (arranque local) y generar_backlog_github.py
├─ .github/
│  ├─ workflows/           # ci-cd.yml (linter, pruebas, Docker, GHCR, Render) y gestion-proyecto.yml
│  ├─ ISSUE_TEMPLATE/      # historia de usuario, tarea técnica y bug
│  ├─ proyecto/            # backlog.json: épicas, historias y sprints para GitHub
│  └─ PULL_REQUEST_TEMPLATE.md
├─ .vscode/                # VS Code: depuración (F5), tareas, intérprete y extensiones recomendadas
├─ docker-compose.yml      # entorno de desarrollo: PostgreSQL + API + frontend
├─ docker-compose.prod.yml # entorno tipo producción con las imágenes de GHCR
├─ render.yaml             # producción en Render (API desde GHCR y sitio estático)
└─ README.md
```

## Módulos del enunciado y dónde están

| # | Módulo | Backend | Frontend |
|---|---|---|---|
| 1 | Usuarios y roles | `apps/usuarios` | Login, Registro, Recuperar contraseña, Mi perfil, Gestión de usuarios y operadores |
| 2 | Destinos | `apps/destinos` | Destinos, Detalle de destino, Gestión (con galería de imágenes) |
| 3 | Paquetes | `apps/paquetes` | Paquetes (filtros), Detalle, Gestión de paquetes y salidas |
| 4 | Ofertas | `apps/ofertas` | Ofertas, Gestión de ofertas |
| 5 | Itinerarios | `apps/itinerarios` | Itinerario en el detalle del paquete y editor día a día |
| 6 | Hoteles y actividades | `apps/servicios` | Gestión de hoteles (con tarifas por temporada) y actividades |
| 7 | Reservas | `apps/reservas` | Reservar, Mis reservas, Detalle con historial de estados, Nueva reserva a nombre de un cliente, Cotizaciones y su conversión en reserva |
| 8 | Seguros | `apps/seguros` | Selección por viajero al reservar, Gestión de seguros |
| 9 | Capacitaciones | `apps/capacitaciones` | Capacitaciones (inscripción e historial), Asistencia e inscripción de participantes por el administrador |
| 10 | Reportes | `apps/reportes` | Resumen con gráficas, Reportes con exportación a PDF y Excel |
| 11 | ~~Chatbot~~ | — | **Retirado** por decisión del Product Owner (ya no es requisito). El contacto es por WhatsApp con cada operador. Ver ÉPICA 11 del backlog |
| 12 | Turismo de naturaleza (modelo BD v2) | `apps/turismo` · `/api/v1/turismo/` ([`docs/API_TURISMO.md`](docs/API_TURISMO.md)) | Sitio: Naturaleza (portafolio con búsqueda y orden), ficha del recorrido con cotizador. Panel: Turismo de naturaleza (indicadores), prestadores con respaldos/oferta/fotos, personas, canales, recorridos con ficha técnica por pestañas (ubicación, caracterización, condición comercial, guion, tarifas, relaciones, riesgos y alistamiento), publicar/cambiar estado, diligenciamientos y su validación, entidades de emergencia, instrumentos, división territorial (los 42 municipios del Valle del Cauca) y 24 catálogos. **Formularios oficiales** con el formato de Word: Portafolio FRM-POR-MV-02 (bloques A–D) y Ficha técnica FT-TN-MV-01 (secciones 1–6), diligenciables, validados e imprimibles |

## Roles

| Rol | Puede |
|---|---|
| Visitante (sin sesión) | Ver destinos, paquetes, ofertas, itinerarios y recorridos de naturaleza publicados (con cotizador); registrarse |
| Cliente | Todo lo anterior + reservar, pagar en línea, ver su historial, inscribirse en capacitaciones |
| Operador turístico | Gestionar sus paquetes, salidas, hoteles, actividades, ofertas e itinerarios; administrar sus reservas y registrarlas a nombre de un cliente; generar cotizaciones y convertirlas en reservas; ver sus reportes; gestionar prestadores, recorridos y fichas técnicas de turismo de naturaleza (permiso `turismo.gestionar`). Requiere aprobación del administrador |
| Administrador | Todo el sistema: usuarios, aprobación de operadores, destinos, categorías, seguros, capacitaciones (incluida la inscripción de participantes), reportes globales y los catálogos y la división territorial de turismo (`turismo.catalogos`) |

## Ejecución local (Windows · PowerShell)

Requisitos: Python 3.12 y Node.js 20.19 o superior.

### Opción rápida: `scripts/iniciar.py` (recomendada en VS Code)

Abra la carpeta del proyecto en VS Code y ejecute `scripts/iniciar.py` (botón ▶ "Run Python File"), o en una terminal desde la raíz:

```powershell
py -3.12 scripts/iniciar.py
```

También puede usar **F5** (pestaña «Ejecutar y depurar»): la carpeta `.vscode/` trae las configuraciones *SIGOT completo*, *API Django* (con puntos de interrupción), *Pruebas del backend*, *Frontend React* y *Depurar todo*; y en `Ctrl+Shift+P → Tasks: Run Task` están las tareas de preparar, iniciar, migrar, probar y compilar. Al abrir la carpeta, VS Code sugiere instalar las extensiones recomendadas (Python, Django, ESLint, Tailwind, SQLTools para PostgreSQL).

La primera vez crea `backend/.venv`, instala dependencias, copia los `.env.example` a `.env`, levanta un PostgreSQL local (si `DATABASE_URL` está vacío), migra, crea el esquema `turismo`, carga los datos de demostración y arranca la API (http://localhost:8000) y el frontend (http://localhost:5173). Ctrl+C detiene ambos. Otras opciones: `--solo-backend`, `--pruebas`, `--preparar`.

### Opción manual · 1. Backend (terminal 1)

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py cargar_esquema --si-falta
python manage.py seed_demo
python manage.py runserver
```

> Si PowerShell no deja activar el entorno, puede usar `.\.venv\Scripts\python.exe` en lugar de `python` en los comandos.

La API queda en http://localhost:8000 y la documentación interactiva (Swagger) en http://localhost:8000/api/docs/.

### Opción manual · 2. Frontend (terminal 2)

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

La aplicación queda en http://localhost:5173.

### Usuarios de demostración

`seed_demo` crea datos de prueba del **Valle del Cauca**: 10 destinos (Cali, Juanchaco y Ladrilleros, San Cipriano, Ginebra, Buga, Lago Calima, El Cerrito, Roldanillo, Farallones de Cali y Madrevieja Videles), 10 paquetes con salidas e itinerarios, hoteles, actividades, ofertas, seguros, reservas, cotizaciones y capacitaciones. En local, con `DEBUG=True` y `DEMO_PASSWORD` vacío, la contraseña de todos es `Sigot2026*`. En Render es el valor que usted ponga en `DEMO_PASSWORD`.

| Rol | Correo |
|---|---|
| Administrador | admin@example.com |
| Operador (Pacífico Travel S.A.S., Cali) | pacifico@example.com |
| Operador (Cordillera Aventura Tours, Buga) | cordillera@example.com |
| Operador pendiente de aprobación | nuevo.operador@example.com |
| Clientes | laura@example.com, andres@example.com, camila@example.com, santiago@example.com, valentina@example.com |

### Pruebas automáticas y linters

```powershell
cd backend; .venv\Scripts\python -m pytest --cov; .venv\Scripts\python -m ruff check .
```

```powershell
cd frontend; npm test; npm run lint
```

## Docker (Linux o WSL)

```bash
docker compose up --build                 # PostgreSQL 16 + API (localhost:8000) + frontend (localhost:5173)
docker compose exec backend pytest        # pruebas dentro del contenedor
docker compose exec backend ruff check .  # linter dentro del contenedor
docker compose -f docker-compose.prod.yml up --build   # imágenes finales: Gunicorn + Nginx (localhost:8080)
```

La API prepara sola la base de datos al arrancar (migraciones, esquema `turismo`, municipios del Valle y datos demo).

## CI/CD (GitHub Actions)

`.github/workflows/ci-cd.yml`, en cada push y pull request a `main` o `develop`:

```
Linter (Ruff, ESLint) ─► Pruebas (pytest + PostgreSQL, Vitest) ─► Docker Compose (construir y probar contenedores)
        └── solo en main ─► Publicar imágenes en GHCR ─► Desplegar en Render ─► verificar /api/health/
```

Detalle de cada criterio de evaluación y su evidencia: [`docs/DEVOPS.md`](docs/DEVOPS.md).

## Despliegue: GHCR + Render + Supabase

> Paso a paso completo, verificación y solución de problemas: [`docs/GUIA_DESPLIEGUE.md`](docs/GUIA_DESPLIEGUE.md).

| Servicio | Dónde | Archivo | URL esperada |
|---|---|---|---|
| Base de datos | Supabase (PostgreSQL) | `backend/scripts/supabase_turismo_madrevieja.sql` | (Session pooler) |
| Imágenes | GHCR | `.github/workflows/ci-cd.yml` | `ghcr.io/jorgecastillo777/sigot-api`, `sigot-web` |
| `sigot-api` | Render (Web Service desde la imagen de GHCR) | `render.yaml`, `backend/Dockerfile` | https://sigot-api-llw9.onrender.com |
| `sigot-web` | Render (Static Site) | `render.yaml` | https://sigot-web.onrender.com |

Resumen: subir a GitHub → el pipeline publica las imágenes en GHCR → **Render → New → Blueprint** con `render.yaml`
(variables `DATABASE_URL`, `DEMO_PASSWORD`) → poner los deploy hooks como secretos `RENDER_DEPLOY_HOOK_API` y
`RENDER_DEPLOY_HOOK_WEB`. Desde ahí, cada push a `main` que pase las pruebas se despliega solo.
Alternativas: frontend en Vercel (`frontend/vercel.json`) o API sin Docker (`backend/scripts/build.sh`).

### Cuentas externas (gratuitas)

| Servicio | Para qué | Qué hacer | Variable(s) en `sigot-api` |
|---|---|---|---|
| Cloudinary | Guardar las imágenes subidas (el disco de Render se borra en cada despliegue) | Crear cuenta y copiar del Dashboard la "API environment variable" | `CLOUDINARY_URL` |
| Brevo | Correos reales (recuperar contraseña, notificaciones de reservas, cotizaciones). Render gratis bloquea SMTP, por eso se usa su API HTTP | Crear cuenta, verificar un remitente (Senders) y crear una API key | `BREVO_API_KEY`, `DEFAULT_FROM_EMAIL` (ej. `SIGOT <su-remitente-verificado@dominio.com>`) |
| Wompi (sandbox) | Pagos en línea de prueba | Crear cuenta de comercio, en Desarrolladores copiar las llaves de **pruebas** y configurar la URL de eventos `https://sigot-api-llw9.onrender.com/api/v1/pagos/webhook/wompi/` | `WOMPI_PUBLIC_KEY`, `WOMPI_PRIVATE_KEY`, `WOMPI_INTEGRITY_SECRET`, `WOMPI_EVENTS_SECRET` |

Mientras no configure Wompi, el botón "Pagar en línea" muestra el aviso "La pasarela de pagos aún no está configurada" y el operador puede marcar la reserva como pagada manualmente.

### Datos de prueba de Wompi (sandbox)

| Medio | Dato | Resultado |
|---|---|---|
| Tarjeta | 4242 4242 4242 4242 (fecha futura, cualquier CVC) | Aprobada |
| Tarjeta | 4111 1111 1111 1111 | Rechazada |
| Nequi | 3991111111 | Aprobada |
| Nequi | 3992222222 | Rechazada |

### Variables de entorno de `sigot-api`

| Variable | Descripción |
|---|---|
| `SECRET_KEY` | La genera Render automáticamente |
| `DEBUG` | `False` en producción |
| `DATABASE_URL` | URI del Session pooler de Supabase |
| `FRONTEND_URL` | URL del sitio (enlaces de correos y retorno de Wompi) |
| `CORS_ALLOWED_ORIGINS` / `CORS_ALLOWED_ORIGIN_REGEXES` | Orígenes que pueden llamar a la API |
| `DEMO_PASSWORD` | Contraseña de los usuarios de demostración |
| `WHATSAPP_CONTACTO` | WhatsApp general de atención (se usa si el operador no tiene uno), con indicativo y sin `+` (ej. 573001234567) |
| `CLOUDINARY_URL` | Almacenamiento de imágenes |
| `BREVO_API_KEY`, `DEFAULT_FROM_EMAIL` | Envío de correos |
| `WOMPI_*` | Llaves de la pasarela (ambiente de pruebas) |

### Límites del plan gratuito de Render

- La API se suspende tras unos 15 minutos sin tráfico. La primera visita puede tardar cerca de un minuto (el frontend muestra un aviso mientras tanto). Abra el sitio unos minutos antes de la sustentación.
- Supabase gratis puede pausar un proyecto sin actividad; si ocurre, reactívelo desde su panel antes de la sustentación.
- El disco del servidor es temporal: por eso las imágenes van a Cloudinary.

## API

- Documentación Swagger: `/api/docs/` · Esquema OpenAPI: `/api/schema/`
- Autenticación: `POST /api/v1/auth/login/` devuelve `access` (30 min) y `refresh` (1 día). Enviar `Authorization: Bearer <access>`.
- Errores en formato uniforme: `{"detail": "...", "errores": {...}}`.
- Listados paginados: `{"count", "total_pages", "page", "next", "previous", "results"}`.
- Módulo de turismo (modelo v2 en Supabase): `/api/v1/turismo/`, ver [`docs/API_TURISMO.md`](docs/API_TURISMO.md).

## Documentación (`docs/`)

| Archivo | Contenido |
|---|---|
| `BACKLOG_FINAL_SIGOT.md` | Backlog final con el estado de cada historia |
| `BACKLOG_SIGOT.md` | Análisis inicial, arquitectura y backlog de planeación |
| `API_TURISMO.md` | Endpoints, permisos y reglas del módulo de turismo |
| `diagrama_er_turismo.png` / `.svg` | Diagrama entidad-relación del esquema `turismo` (58 tablas) |
| `MODELO_DATOS_SIGOT.md` | Diagrama entidad-relación de las 26 tablas de SIGOT (Mermaid) |
| `CASOS_DE_USO.md` | Actores, diagrama y especificación de los casos de uso |
| `MANUAL_USUARIO.md` | Guía de uso por rol: visitante, cliente, operador y administrador |
| `GUIA_DESPLIEGUE.md` | Paso a paso GitHub → GHCR → Render + Supabase, con verificación y solución de problemas |
| `DEVOPS.md` | Evidencia de cada criterio: Docker, CI/CD, linter, pruebas, GHCR, Render y GitHub Projects |
| `scrum/` | Roles, plan de sprints, actas (planeación, revisión, retrospectiva), reuniones y guía de GitHub Projects |
