# Guía de despliegue de SIGOT: GitHub → GHCR → Render (+ Supabase)

```
 push a main ─► GitHub Actions: linter ─► pruebas ─► Docker Compose ─► GHCR ─► Render
                                                                       │         │
 Navegador ──► Render static site (sigot-web) ──HTTPS──► Render web service (sigot-api, imagen de GHCR) ──SSL──► Supabase PostgreSQL
```

Orden: **0** GitHub → **1** Supabase → **2** imágenes en GHCR → **3** Render → **4** conectar Render con el pipeline →
**5** tablero Scrum. Todo con planes gratuitos y las cuentas del equipo.

---

## Paso 0. Subir el proyecto a GitHub

1. Cree un repositorio **vacío** en GitHub llamado `sigot` (sin README ni .gitignore).
2. En PowerShell, dentro de la carpeta del proyecto:

```powershell
git init
```

```powershell
git add .
```

```powershell
git commit -m "SIGOT: proyecto completo con enfoque Valle del Cauca y DevOps"
```

```powershell
git branch -M main
```

```powershell
git remote add origin https://github.com/jorgecastillo777/sigot.git
```

```powershell
git push -u origin main
```

```powershell
git checkout -b develop; git push -u origin develop
```

> El `.gitignore` excluye `backend/.env`, `backend/.pgdata/`, `node_modules/`, `dist/` y los reportes. Antes del
> push revise con `git status` que no aparezca ningún `.env`.

✅ En **Actions** corre **CI/CD**: linter, pruebas y Docker deben quedar en verde; *Publicar imágenes en GHCR* también
corre (es push a `main`). *Desplegar en Render* muestra avisos amarillos hasta el paso 4: es normal.

---

## Paso 1. Base de datos en Supabase

1. **New project** → nombre `sigot` → región cercana → contraseña de BD (guárdela; no la comparta).
2. **SQL Editor → New query**: pegue `backend/scripts/supabase_turismo_madrevieja.sql` y pulse **Run**
   (crea el esquema `turismo`: 58 tablas, vistas, triggers, RLS y datos de prueba).
   > Si ya lo ejecutó antes, **no lo repita** (borra y recrea el esquema). Los 42 municipios del Valle
   > (`valle_del_cauca_territorio.sql`) los agrega solo la API al arrancar.
3. **Connect → Session pooler** → copie la URI y reemplace `[YOUR-PASSWORD]`:

```
postgresql://postgres.<referencia>:<contraseña>@aws-0-<region>.pooler.supabase.com:5432/postgres
```

Esa URI es `DATABASE_URL`. Si la contraseña tiene `@`, `#` o `/`, cámbiela por una sin símbolos.

---

## Paso 2. Imágenes en GHCR

El job **Publicar imágenes en GHCR** crea dos paquetes: `ghcr.io/jorgecastillo777/sigot-api` y `ghcr.io/jorgecastillo777/sigot-web`
(etiquetas `latest` y `sha-<commit>`).

1. GitHub → su perfil → **Packages** → `sigot-api` → **Package settings** → *Change visibility* → **Public**
   (así Render la descarga sin credenciales). Repita con `sigot-web`.
2. En *Manage Actions access* del paquete confirme que el repositorio `sigot` tiene rol **Write**.

✅ `docker pull ghcr.io/jorgecastillo777/sigot-api:latest` funciona sin iniciar sesión.

---

## Paso 3. Producción en Render

1. Render → **New → Blueprint** → conecte GitHub → elija `sigot`. Render lee `render.yaml` y propone:
   - **sigot-api**: *Web Service* desde la imagen `ghcr.io/jorgecastillo777/sigot-api:latest`;
   - **sigot-web**: *Static Site* compilado desde `frontend/`.
2. Complete las variables secretas de `sigot-api`:

| Variable | Valor |
|---|---|
| `DATABASE_URL` | URI del paso 1.3 |
| `DEMO_PASSWORD` | Contraseña de los usuarios demo (mín. 8 caracteres, letras y números) |
| `WHATSAPP_CONTACTO` | WhatsApp general de atención (respaldo si el operador no tiene uno), con indicativo y sin `+` |

Las de Cloudinary, Brevo y Wompi pueden quedar vacías.

3. **Apply**. Al arrancar, el contenedor (`backend/docker/entrypoint.sh`) espera la BD, aplica migraciones, el territorio
   del Valle y los datos demo (solo si la BD está vacía), y levanta Gunicorn.

✅ Verificación:
- `https://sigot-api-llw9.onrender.com/api/health/` → `{"status": "ok", "database": "ok", ...}`
- `https://sigot-api-llw9.onrender.com/api/docs/` → Swagger
- `https://sigot-web.onrender.com` → «Descubre el Valle del Cauca»

Si Render asignó otros nombres, ajuste `VITE_API_URL` (en `sigot-web`) y `FRONTEND_URL` / `CORS_ALLOWED_ORIGINS`
(en `sigot-api`) y vuelva a desplegar.

---

## Paso 4. Conectar Render con el pipeline (despliegue continuo)

1. Render → `sigot-api` → **Settings → Deploy Hook** → copie la URL. Igual en `sigot-web`.
2. GitHub → repositorio → **Settings → Secrets and variables → Actions**:
   - *Secrets*: `RENDER_DEPLOY_HOOK_API` y `RENDER_DEPLOY_HOOK_WEB` con esas URL;
   - *Variables*: `API_URL` = `https://sigot-api-llw9.onrender.com` y `WEB_URL` = `https://sigot-web.onrender.com`.
3. Opcional: **Settings → Environments → produccion** → *Required reviewers* para aprobar cada despliegue.

✅ El siguiente push a `main` ejecuta el ciclo completo: linter → pruebas → Docker → GHCR → Render → `/api/health/` = ok.

---

## Paso 5. Tablero Scrum

**Actions → Gestión del proyecto → Run workflow**, y luego cree el tablero como indica
[`scrum/GITHUB_PROJECTS.md`](scrum/GITHUB_PROJECTS.md).

---

## Lista de verificación final

| # | Prueba | Resultado esperado |
|---|---|---|
| 1 | Pestaña **Actions** | Última ejecución de **CI/CD** en verde |
| 2 | Pestaña **Packages** | `sigot-api` y `sigot-web` con la etiqueta del último commit |
| 3 | `.../api/health/` | `status: ok` y `database: ok` |
| 4 | Sitio en Render | Portada «Descubre el Valle del Cauca»; destinos de Cali, Juanchaco, Calima… |
| 5 | Iniciar sesión como `pacifico@example.com` | Panel de operador con *Turismo de naturaleza → Abrir formularios* |
| 6 | Formularios FRM-POR-MV-02 y FT-TN-MV-01 | Validan, guardan e imprimen con el formato oficial |
| 7 | **Projects** | Tablero con 7 sprints, 16 épicas y 105 historias |
| 8 | Local: `docker compose up --build` | Sitio en `localhost:5173` y API en `localhost:8000` |

---

## Solución de problemas

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| Render no puede descargar la imagen | El paquete de GHCR es privado | Paso 2: visibilidad **Public** |
| *password authentication failed* en los logs | Contraseña mal escrita en `DATABASE_URL` | Copie de nuevo la URI del **Session pooler** |
| *Network is unreachable* | Se usó la conexión directa (IPv6) | Use la URI del **Session pooler** |
| `database: error` tras días sin uso | Supabase pausó el proyecto gratuito | **Restore project** en Supabase |
| La primera carga tarda ~1 minuto | Render gratis duerme la API tras 15 min | Abra el sitio unos minutos antes de la sustentación |
| Error de red/CORS al iniciar sesión | URL distintas a las de `render.yaml` | Ajuste `VITE_API_URL`, `FRONTEND_URL` y `CORS_ALLOWED_ORIGINS` |
| El job de despliegue solo muestra avisos | Faltan los secretos de los deploy hooks | Paso 4 |
| Falla *Publicar imágenes en GHCR* (403) | El repositorio no tiene permiso sobre el paquete | Paso 2.2 |

## Alternativa: frontend en Vercel

**Add New → Project** → Root Directory `frontend` → variable `VITE_API_URL=https://sigot-api-llw9.onrender.com/api/v1`
(ya existe `frontend/vercel.json`). Agregue la URL de Vercel a `CORS_ALLOWED_ORIGINS` de `sigot-api`.
