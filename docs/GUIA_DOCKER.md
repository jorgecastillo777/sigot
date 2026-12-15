# Guía de Docker de SIGOT

Cómo está dockerizado SIGOT, cómo arrancar los contenedores y dónde se ve Docker en cada etapa (local, CI/CD, GHCR y Render).

## 1. Conceptos en una línea

| Concepto | Qué es | En SIGOT |
|---|---|---|
| **Dockerfile** | Receta para construir una imagen | `backend/Dockerfile`, `frontend/Dockerfile` |
| **Imagen** | Paquete listo con el código y sus dependencias | `sigot-api`, `sigot-web` |
| **Contenedor** | Una imagen en ejecución | `db`, `backend`, `frontend` |
| **Docker Compose** | Archivo que levanta varios contenedores juntos | `docker-compose.yml`, `docker-compose.prod.yml` |
| **Volumen** | Disco que guarda datos aunque se borre el contenedor | `pgdata` (datos de PostgreSQL) |
| **Registro** | "Tienda" donde se publican las imágenes | GHCR (`ghcr.io/jorgecastillo777/...`) |

## 2. Archivos de Docker del proyecto

| Archivo | Para qué sirve |
|---|---|
| `backend/Dockerfile` | Imagen de la API (Python 3.12 + Django + Gunicorn). Tiene 3 etapas: `base` (dependencias), `dev` (+ pytest y ruff) y `prod` (imagen final, usuario sin privilegios, `collectstatic`, `HEALTHCHECK`). |
| `backend/docker/entrypoint.sh` | Lo primero que ejecuta el contenedor de la API: espera a PostgreSQL, corre migraciones, crea el esquema `turismo` y carga los datos demo si la base está vacía. |
| `frontend/Dockerfile` | Imagen del frontend. Etapas: `dev` (servidor de Vite), `build` (compila React) y `prod` (Nginx sirviendo el sitio compilado). |
| `frontend/nginx.conf` | Configuración de Nginx para la aplicación React (rutas, caché). |
| `docker-compose.yml` | Entorno de **desarrollo**: 3 contenedores con recarga automática al editar el código. |
| `docker-compose.prod.yml` | Entorno **tipo producción**: las mismas imágenes finales que se publican en GHCR. |
| `.github/workflows/ci-cd.yml` | Pipeline que construye, prueba y publica las imágenes. |
| `render.yaml` | Le dice a Render que ejecute la imagen Docker publicada en GHCR. |

**Multi-stage build:** un solo Dockerfile produce varias imágenes. La de producción no lleva herramientas de prueba, así es más pequeña y segura.

## 3. Los 3 contenedores

```
        Navegador
           │
   ┌───────▼────────┐      ┌────────────────┐      ┌──────────────────┐
   │   frontend     │ ───► │    backend     │ ───► │        db        │
   │ React (Vite /  │ HTTP │ Django REST +  │ SQL  │  PostgreSQL 16   │
   │ Nginx)         │      │ Gunicorn       │      │  volumen pgdata  │
   └────────────────┘      └────────────────┘      └──────────────────┘
```

| Contenedor | Imagen base | Puerto (desarrollo) | Puerto (tipo producción) |
|---|---|---|---|
| `db` | `postgres:16-alpine` | 5432 | interno |
| `backend` | `python:3.12-slim` | 8000 | 8000 |
| `frontend` | `node:22-alpine` / `nginx:1.27-alpine` | 5173 | 8080 |

El orden de arranque lo controlan los *healthchecks*: `backend` espera a que `db` esté sana, y `frontend` espera a que `backend` responda en `/api/health/`.

## 4. Requisitos (Windows)

1. Instalar **Docker Desktop** desde la página oficial de Docker (pide activar **WSL 2**; aceptar y reiniciar).
2. Abrir Docker Desktop y esperar a que abajo a la izquierda diga **Engine running**.
3. Comprobar en PowerShell:

```powershell
docker --version
docker compose version
```

## 5. Arrancar SIGOT con Docker (desarrollo)

En PowerShell, dentro de la carpeta del proyecto (donde está `docker-compose.yml`):

```powershell
docker compose up --build
```

La primera vez tarda varios minutos (descarga imágenes e instala dependencias). Cuando termine:

| Qué | Dirección |
|---|---|
| Sitio web | http://localhost:5173 |
| API (Swagger) | http://localhost:8000/api/docs/ |
| Estado de la API | http://localhost:8000/api/health/ |

Para usarlo sin que ocupe la terminal, agregar `-d` (segundo plano):

```powershell
docker compose up --build -d
```

## 6. Comandos para la demostración

| Comando | Qué muestra |
|---|---|
| `docker compose ps` | Los 3 contenedores, su estado (`healthy`) y sus puertos |
| `docker compose logs backend` | Lo que hizo la API al arrancar (migraciones, datos demo) |
| `docker compose logs -f backend` | Los registros en vivo (salir con `Ctrl + C`) |
| `docker images` | Las imágenes construidas |
| `docker compose exec backend pytest` | Ejecuta las pruebas automáticas **dentro** del contenedor |
| `docker compose exec backend ruff check .` | Ejecuta el linter dentro del contenedor |
| `docker compose exec db psql -U sigot -d sigot -c "\dt"` | Lista las tablas de PostgreSQL dentro del contenedor |
| `docker compose exec backend python manage.py showmigrations` | Migraciones aplicadas |
| `docker stats` | Consumo de CPU y memoria de cada contenedor (salir con `Ctrl + C`) |
| `docker compose stop` | Detiene los contenedores (se pueden volver a encender) |
| `docker compose down` | Detiene y borra los contenedores (los datos quedan en el volumen) |
| `docker compose down -v` | Borra también el volumen (base de datos desde cero) |

## 7. Entorno tipo producción (imágenes finales)

Construye las imágenes `prod` (Gunicorn + Nginx), las mismas que se publican en GHCR:

```powershell
docker compose -f docker-compose.prod.yml up --build -d
```

- Sitio: http://localhost:8080
- API: http://localhost:8000/api/health/

Para apagarlo:

```powershell
docker compose -f docker-compose.prod.yml down
```

## 8. Dónde se ve Docker fuera de la PC

| Lugar | Qué se ve | Cómo llegar |
|---|---|---|
| **GitHub Actions** | El job *Docker Compose (construir y probar contenedores)* construye los 3 contenedores en un servidor de GitHub y comprueba que respondan | Repositorio → **Actions** → última ejecución de *CI/CD* |
| **GHCR** | Las imágenes `sigot-api` y `sigot-web` publicadas en cada cambio a `main` | Repositorio → derecha → **Packages** |
| **Render** | La API corre como contenedor desde la imagen de GHCR (región Virginia) | Render → `sigot-api-llw9` → **Settings** (Image URL) y **Logs** |

Flujo completo:

```
git push → GitHub Actions (lint + pruebas + docker compose) → publica imágenes en GHCR
        → Render descarga la imagen de la API y la ejecuta → https://sigot-api-llw9.onrender.com
```

El frontend en Render es un *Static Site* (archivos compilados) y la base de datos de producción es PostgreSQL en Supabase; en local y en el CI, ambos corren como contenedores.

## 9. Problemas comunes

| Síntoma | Solución |
|---|---|
| `docker: command not found` / `error during connect` | Abrir Docker Desktop y esperar **Engine running** |
| `port is already allocated` (5432, 8000 o 5173) | Otro programa usa ese puerto: cerrarlo, o detener otro PostgreSQL local |
| El frontend no carga al principio | Esperar: arranca cuando el backend está `healthy` (ver `docker compose ps`) |
| Cambios en dependencias no se ven | Reconstruir: `docker compose up --build` |
| Quiero empezar de cero | `docker compose down -v` y luego `docker compose up --build` |

## 10. Preguntas que puede hacer el profesor

- **¿Qué diferencia hay entre imagen y contenedor?** La imagen es la plantilla; el contenedor es esa plantilla en ejecución. De una imagen salen muchos contenedores.
- **¿Por qué Docker?** El sistema corre igual en cualquier PC, en GitHub Actions y en Render: "funciona en mi máquina" deja de ser un problema.
- **¿Qué hace Docker Compose?** Levanta los 3 servicios con un comando, los conecta en una red interna (el backend llega a la base con el nombre `db`) y controla el orden de arranque.
- **¿Cómo se comunican los contenedores?** Por la red interna que crea Compose, usando el nombre del servicio como dirección (`postgres://sigot:sigot@db:5432/sigot`).
- **¿Dónde se guardan los datos?** En el volumen `pgdata`; sobreviven aunque se borre el contenedor.
- **¿Qué es multi-stage?** Varias etapas en un Dockerfile: la imagen final solo lleva lo necesario para producción.
- **¿Qué es el healthcheck?** Una prueba periódica que Docker hace al contenedor para saber si está sano (`/api/health/` en la API).
- **¿Qué es GHCR?** GitHub Container Registry: donde el pipeline publica las imágenes para que Render las descargue.
- **¿Por qué la imagen de producción usa un usuario `sigot`?** Por seguridad: el proceso no corre como `root`.
