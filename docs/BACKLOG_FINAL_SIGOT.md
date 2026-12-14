# SIGOT — Product Backlog final (v3)

> Estado al **13/12/2026**. Versión de planeación (análisis, arquitectura y modelo de datos): [`BACKLOG_SIGOT.md`](BACKLOG_SIGOT.md). Se conservan los mismos IDs de historia.
>
> **Leyenda:** ✅ Hecho · 🟡 Hecho con alcance reducido (ver nota) · ⏳ Pendiente (necesita una acción del equipo) · ⛔ Fuera de alcance
> **Prioridad MoSCoW:** M = Must · S = Should · C = Could. **Pts** = estimación Fibonacci.

## Resumen

| Épica | Módulo | Historias | ✅ | 🟡 | ⏳ | ⛔ |
|---|---|---|---|---|---|---|
| 0 Infraestructura y despliegue | — | 8 | 7 | 0 | 1 | 0 |
| 1 Usuarios y roles | 1 | 8 | 8 | 0 | 0 | 0 |
| 2 Destinos | 2 | 5 | 5 | 0 | 0 | 0 |
| 3 Hoteles y actividades | 6 | 4 | 4 | 0 | 0 | 0 |
| 4 Paquetes | 3 | 7 | 7 | 0 | 0 | 0 |
| 5 Ofertas | 4 | 4 | 4 | 0 | 0 | 0 |
| 6 Itinerarios | 5 | 4 | 4 | 0 | 0 | 0 |
| 7 Reservas, cotizaciones y pagos | 7 | 13 | 13 | 0 | 0 | 0 |
| 8 Seguros | 8 | 4 | 4 | 0 | 0 | 0 |
| 9 Capacitaciones | 9 | 4 | 4 | 0 | 0 | 0 |
| 10 Reportes | 10 | 8 | 8 | 0 | 0 | 0 |
| 11 Chatbot (retirado) | 11 | 6 | 0 | 0 | 0 | 6 |
| 12 Interfaz y experiencia | — | 7 | 7 | 0 | 0 | 0 |
| 13 Calidad y documentación | — | 3 | 3 | 0 | 0 | 0 |
| 14 Turismo de naturaleza (BD v2) | 12 | 12 | 12 | 0 | 0 | 0 |
| 15 DevOps (Docker, CI/CD, GHCR, Render, Scrum) | — | 8 | 7 | 1 | 0 | 0 |
| **Total** (284 pts vigentes) | | **105** | **97** | **1** | **1** | **6** |

Todo el código está terminado y en producción desde el 14/12/2026 (GitHub → GHCR → Render + Supabase). Queda abierto: HU-15.7 (el equipo termina de organizar el tablero de GitHub Projects) y HU-00.7 (cuenta de Cloudinary para imágenes persistentes, opcional).

## Roles y permisos (implementados)

Los permisos se guardan por rol en la base de datos (`backend/apps/usuarios/permisos.py`); el Administrador siempre los tiene todos.

| Permiso | Admin | Operador | Cliente | Visitante |
|---|---|---|---|---|
| Ver destinos, paquetes y ofertas | ✅ | ✅ | ✅ | ✅ |
| `usuarios.gestionar` (usuarios, roles, aprobar operadores) | ✅ | — | — | — |
| `destinos.gestionar` (destinos y categorías) | ✅ | — | — | — |
| `servicios.gestionar` (hoteles, tarifas, actividades) | ✅ | ✅ propios | — | — |
| `paquetes.gestionar`, `ofertas.gestionar`, `itinerarios.gestionar` | ✅ | ✅ propios | — | — |
| `reservas.gestionar`, `cotizaciones.gestionar` | ✅ | ✅ de sus paquetes | — | — |
| `reservas.crear` (reservar y pagar en línea) | ✅ | — | ✅ | — |
| `seguros.gestionar`, `capacitaciones.gestionar` | ✅ | — | — | — |
| `capacitaciones.inscribirse` | ✅ | ✅ | ✅ | — |
| `reportes.ver` | ✅ globales | ✅ de su empresa | — | — |
| `turismo.gestionar` (prestadores, recorridos, ficha técnica, diligenciamientos) | ✅ | ✅ | — | — |
| `turismo.catalogos` (24 catálogos, territorio, instrumentos) | ✅ | — | — | — |
| Ver y cotizar recorridos de naturaleza publicados | ✅ | ✅ | ✅ | ✅ |

---

## ÉPICA 0 — Infraestructura y despliegue

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-00.1 | Como equipo quiero un repositorio con backend y frontend separados | `backend/` + `frontend/`, `.gitignore`, `README.md`, arranque local en un paso con `scripts/iniciar.py` | M | 2 | ✅ |
| HU-00.2 | Como equipo quiero el proyecto configurado por entornos | `python-decouple`; PostgreSQL en todos los entornos: Supabase por `DATABASE_URL` y `pgserver` en local | M | 3 | ✅ |
| HU-00.3 | Como evaluador quiero ver la app desplegada | API en Render desde la imagen de GHCR y frontend como sitio estático de Render (`render.yaml`, health check `/api/health/`); base de datos PostgreSQL en Supabase (`DATABASE_URL`). Vercel queda como alternativa (`frontend/vercel.json`). **En producción:** https://sigot-web.onrender.com y https://sigot-api-llw9.onrender.com (14/12/2026) | M | 5 | ✅ |
| HU-00.4 | Como equipo quiero despliegue continuo | `.github/workflows/ci-cd.yml`: linter, pruebas, Docker, GHCR y despliegue en Render. Activo: cada push a `main` despliega solo con los deploy hooks. Ver HU-15.4 | M | 3 | ✅ |
| HU-00.5 | Como desarrollador quiero documentación interactiva de la API | Swagger `/api/docs/`, ReDoc `/api/redoc/`, esquema `/api/schema/` | M | 1 | ✅ |
| HU-00.6 | Como evaluador quiero datos de prueba | `seed_demo` (se ejecuta solo con BD vacía en `backend/scripts/build.sh`): admin, 2 operadores + 1 pendiente, 5 clientes, 10 destinos, 10 paquetes con salidas e itinerarios, hoteles, actividades, ofertas, seguros, reservas, cotizaciones, capacitaciones y FAQ | M | 3 | ✅ |
| HU-00.8 | Como desarrollador quiero abrir el proyecto listo en VS Code | `.vscode/`: depuración con F5 (SIGOT completo, API Django, pytest, frontend en Chrome, depurar todo), tareas (preparar, iniciar, migrar, probar, compilar), intérprete `backend/.venv` y extensiones recomendadas | S | 1 | ✅ |
| HU-00.7 | Como equipo quiero imágenes persistentes | Almacenamiento Cloudinary activado por `CLOUDINARY_URL`. **Falta:** crear la cuenta y poner la variable en Render | M | 2 | ⏳ |

## ÉPICA 1 — Usuarios y roles (Módulo 1)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-01.1 | Como visitante quiero registrarme como cliente | Correo y documento únicos, contraseña validada, aceptación de tratamiento de datos, correo de bienvenida (`/registro`) | M | 3 | ✅ |
| HU-01.2 | Como usuario quiero iniciar y cerrar sesión | JWT (acceso 30 min, refresco 1 día con rotación); logout invalida el refresh (blacklist); redirección al panel | M | 3 | ✅ |
| HU-01.3 | Como usuario quiero editar mi perfil y cambiar mi contraseña | `/panel/perfil`: foto de perfil (JPG/PNG/WEBP de hasta 5 MB, se puede cambiar o quitar), datos personales y cambio de contraseña con validación de la actual | M | 2 | ✅ |
| HU-01.4 | Como usuario quiero recuperar mi contraseña | Correo con enlace de un solo uso que vence en 1 hora; respuesta igual si el correo no existe | M | 3 | ✅ |
| HU-01.5 | Como admin quiero administrar usuarios | Tabla con búsqueda y filtros, crear, editar, activar/desactivar (sin borrado físico) | M | 3 | ✅ |
| HU-01.6 | Como admin quiero asignar roles y permisos | Cambio de rol en el formulario de usuario y pantalla **Roles y permisos** (`/panel/roles`): casillas por permiso para cada rol, guardado en `/api/v1/roles/`; el Administrador conserva todos | M | 2 | ✅ |
| HU-01.7 | Como operador quiero registrar los datos de mi empresa | Registro con razón social, NIT, RNT, ciudad y WhatsApp; queda pendiente; el admin aprueba/revoca y se notifica por correo; "Mi empresa" en el perfil | M | 3 | ✅ |
| HU-01.8 | Como sistema quiero controlar el acceso por rol | 401/403 en la API, `RutaProtegida` en el frontend, menú según permisos, límite de intentos en login (10/min) | M | 3 | ✅ |

## ÉPICA 2 — Destinos turísticos (Módulo 2)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-02.1 | Como admin quiero gestionar categorías | CRUD; una categoría con destinos no se puede borrar (PROTECT con mensaje) | M | 1 | ✅ |
| HU-02.2 | Como admin quiero registrar, editar y eliminar destinos | Nombre, categoría, descripción, ubicación (lat/lng), destacado, activo; confirmación al eliminar | M | 3 | ✅ |
| HU-02.3 | Como admin quiero subir varias imágenes por destino | Galería: JPG/PNG/WEBP, máx. 5 MB, imagen principal (validado en frontend y backend) | M | 2 | ✅ |
| HU-02.4 | Como visitante quiero explorar destinos | Tarjetas, filtro por categoría, búsqueda sin tildes, paginación (`/destinos`) | M | 3 | ✅ |
| HU-02.5 | Como visitante quiero ver el detalle de un destino | Galería, descripción, clima, mejor época, mapa embebido (OpenStreetMap), enlace a Google Maps y paquetes que lo incluyen | M | 3 | ✅ |

## ÉPICA 3 — Hoteles y actividades (Módulo 6)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-06.1 | Como operador/admin quiero registrar hoteles | CRUD, destino, estrellas 1–5 (restricción en BD), precio desde | M | 2 | ✅ |
| HU-06.2 | Como operador quiero administrar tarifas y disponibilidad | Habitación, temporada, capacidad, precio por noche, habitaciones disponibles; tarifa única por hotel/habitación/temporada | M | 3 | ✅ |
| HU-06.3 | Como operador quiero registrar actividades | Destino, tipo, precio, horario, duración, cupo | M | 2 | ✅ |
| HU-06.4 | Como operador quiero asociar hoteles y actividades a paquetes | Desde el formulario del paquete (hoteles con noches) | M | — | ✅ |

## ÉPICA 4 — Paquetes turísticos (Módulo 3)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-03.1 | Como operador quiero crear paquetes | Precio/persona, días/noches (noches ≤ días), cupos, estado BORRADOR/PUBLICADO/INACTIVO | M | 3 | ✅ |
| HU-03.2 | Como operador quiero asociar destinos, hoteles y actividades | Selectores múltiples; hoteles con noches; seguros ofrecidos | M | 5 | ✅ |
| HU-03.3 | Como operador quiero configurar la disponibilidad | "Salidas y cupos": fecha única por paquete, cupos disponibles ≤ totales, sin fechas pasadas | M | 3 | ✅ |
| HU-03.4 | Como operador quiero subir imágenes del paquete | Galería con imagen principal | M | 2 | ✅ |
| HU-03.5 | Como operador quiero publicar, editar y eliminar | Un paquete con reservas no se elimina (mensaje); se puede inactivar | M | 2 | ✅ |
| HU-03.6 | Como visitante quiero buscar y filtrar paquetes | Texto, destino, categoría, precio mín/máx, duración, fecha, con oferta; orden por precio o nombre | M | 3 | ✅ |
| HU-03.7 | Como visitante quiero ver el detalle del paquete | Itinerario, hoteles, actividades, seguros, precio con oferta, próximas salidas, botón Reservar y contacto por WhatsApp | M | 3 | ✅ |

## ÉPICA 5 — Ofertas y promociones (Módulo 4)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-04.1 | Como operador/admin quiero crear ofertas | Porcentaje (≤ 100) o valor fijo, fechas válidas, paquetes asociados | M | 3 | ✅ |
| HU-04.2 | Como sistema quiero aplicar el descuento automáticamente | Solo ofertas vigentes; si hay varias, la mejor; calculado en el backend | M | 2 | ✅ |
| HU-04.3 | Como visitante quiero ver ofertas y destacados en el inicio | Secciones "Ofertas vigentes" y "Paquetes destacados", precio tachado y cuenta regresiva ("Quedan N días") en el inicio y en Ofertas | M | 2 | ✅ |
| HU-04.4 | Como admin quiero administrar promociones | Activar/desactivar, estado vigente/vencida/futura, destacar | S | 1 | ✅ |

## ÉPICA 6 — Itinerarios (Módulo 5)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-05.1 | Como operador quiero crear el itinerario de un paquete | El editor genera los días según la duración (`/panel/paquetes/:id/itinerario`) | M | 3 | ✅ |
| HU-05.2 | Como operador quiero organizar actividades por día y horario | Ítems con hora y duración; sin cruces de horario (validado en frontend y backend) | M | 5 | ✅ |
| HU-05.3 | Como operador quiero asociar el hotel de cada noche | Solo hoteles, actividades y destinos del paquete | M | 1 | ✅ |
| HU-05.4 | Como usuario quiero consultar el itinerario | Línea de tiempo por día en el detalle del paquete y botón **Imprimir** (la impresión oculta el menú y el pie) | M | 2 | ✅ |

## ÉPICA 7 — Reservas, cotizaciones y pagos (Módulo 7)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-07.1 | Como cliente quiero consultar disponibilidad | Solo salidas con cupo; cupos visibles | M | 2 | ✅ |
| HU-07.2 | Como cliente quiero solicitar una reserva individual | Formulario de una página: viajeros, seguros y resumen de precio en vivo (`/reservar/:salidaId`) | M | 5 | ✅ |
| HU-07.3 | Como cliente/operador quiero una reserva grupal | Nombre del grupo y 6 personas o más | M | 3 | ✅ |
| HU-07.4 | Como sistema quiero calcular los valores automáticamente | Subtotal, descuento, seguros y total en el backend; cupos apartados en transacción (sin sobreventa) | M | 3 | ✅ |
| HU-07.5 | Como operador quiero gestionar el estado | PENDIENTE → CONFIRMADA → PAGADA → COMPLETADA, CANCELADA; historial; al cancelar se devuelven cupos | M | 3 | ✅ |
| HU-07.6 | Como cliente quiero consultar mis reservas | "Mis reservas", detalle, cancelar cuando aplica | M | 2 | ✅ |
| HU-07.7 | Como operador/admin quiero el historial de reservas | Filtros por estado, fecha, paquete y búsqueda | M | 2 | ✅ |
| HU-07.8 | Como operador quiero generar cotizaciones | CRUD con vigencia, PDF, envío por correo, aceptada/rechazada y **conversión en reserva** (`/panel/cotizaciones/:id/convertir`); bloqueada si fue convertida, rechazada, vencida o el cliente no tiene cuenta | S | 5 | ✅ |
| HU-07.9 | Como cliente quiero un comprobante de reserva | PDF descargable con código | C | 2 | ✅ |
| HU-07.10 | *(nueva)* Como operador quiero registrar una reserva a nombre de un cliente | Búsqueda de cliente por nombre, correo o documento; primer viajero prellenado; cupos apartados y correo al cliente (`/panel/reservas/nueva`) | M | 5 | ✅ |
| HU-07.11 | *(nueva)* Como cliente quiero pagar en línea | Wompi sandbox: checkout firmado, webhook con verificación de firma y monto, página de resultado; sin llaves responde 503 con mensaje | M | 5 | ✅ |
| HU-07.12 | *(nueva)* Como operador quiero registrar un pago recibido | "Marcar como pagada" registra un pago manual | S | 1 | ✅ |
| HU-07.13 | *(nueva)* Como cliente quiero recibir notificaciones por correo | Correos de reserva creada y cambios de estado vía API de Brevo | S | 2 | ✅ |

## ÉPICA 8 — Seguros de viajeros (Módulo 8)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-08.1 | Como admin quiero registrar seguros | Nombre, aseguradora, cobertura, costo, cobro por persona o por día | M | 2 | ✅ |
| HU-08.2 | Como operador quiero asociar seguros a mis paquetes | "Seguros ofrecidos" en el paquete | M | 1 | ✅ |
| HU-08.3 | Como cliente quiero elegir seguro por viajero | Se suma al total automáticamente | M | 2 | ✅ |
| HU-08.4 | Como operador quiero ver los seguros de cada reserva | En el detalle de la reserva, por viajero | M | 1 | ✅ |

## ÉPICA 9 — Capacitaciones (Módulo 9)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-09.1 | Como admin quiero registrar capacitaciones | Público (operadores, clientes o ambos), modalidad, lugar/enlace, fecha, horario válido, cupo | M | 2 | ✅ |
| HU-09.2 | Como admin quiero registrar participantes | "Agregar participante": solo usuarios del público, sin duplicados, respeta cupo | M | 2 | ✅ |
| HU-09.3 | Como admin quiero gestionar la asistencia | Marcar asistencia y ver el % (desde el día de la capacitación) | M | 2 | ✅ |
| HU-09.4 | Como operador/cliente quiero inscribirme y ver mi historial | Próximas y pasadas, inscribirse/cancelar, asistió sí/no | S | 2 | ✅ |

## ÉPICA 10 — Reportes administrativos (Módulo 10)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-10.1 | Como admin quiero un dashboard con KPIs | Reservas, ingresos del mes, clientes nuevos, ocupación de próximas salidas; gráficas de barras y torta | M | 3 | ✅ |
| HU-10.2 | Como admin quiero el reporte de reservas | Rango de fechas y estado | M | 2 | ✅ |
| HU-10.3 | Como admin quiero consultar ingresos | Solo reservas pagadas/completadas | M | 2 | ✅ |
| HU-10.4 | Como admin quiero los paquetes más vendidos | Ranking con gráfica | M | 2 | ✅ |
| HU-10.5 | Como admin quiero el reporte de clientes | Reservas y gasto por cliente | M | 2 | ✅ |
| HU-10.6 | Como admin quiero estadísticas de actividades | Actividades más incluidas (además: reporte de capacitaciones) | S | 2 | ✅ |
| HU-10.7 | Como admin quiero exportar a PDF y Excel | Botones PDF y XLSX funcionales; cada exportación queda en el historial | M | 5 | ✅ |
| HU-10.8 | Como operador quiero los reportes de mis paquetes | Mismos reportes limitados a su empresa | S | 2 | ✅ |

## ÉPICA 11 — Chatbot (Módulo 11) · ⛔ RETIRADA

> **Retirado del alcance por decisión del Product Owner (14/12/2026):** el chatbot ya no hace parte de los requisitos para la continuación del proyecto. Se eliminó del código (app, widget, panel, permiso `chatbot.gestionar` y datos demo) y la migración `usuarios/0004_retirar_chatbot` borra sus tablas. El contacto con los viajeros queda por WhatsApp directo con cada operador. Las historias se conservan como registro de la decisión.

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-11.1 | Como admin quiero administrar preguntas frecuentes | "Chatbot: preguntas" con palabras clave, categoría y orden | M | 2 | ⛔ |
| HU-11.2 | Como visitante quiero preguntar al chatbot | Burbuja en todas las páginas; responde por intenciones y FAQ; conversaciones guardadas | M | 3 | ⛔ |
| HU-11.3 | Como visitante quiero información de destinos, paquetes y precios | Consulta la BD en vivo y responde con tarjetas y enlaces | M | 5 | ⛔ |
| HU-11.4 | Como visitante quiero contactar por WhatsApp | Enlace `wa.me` con mensaje prellenado | M | 1 | ⛔ |
| HU-11.5 | Como visitante quiero respuestas rápidas | Sugerencias en botones | S | 1 | ⛔ |
| HU-11.6 | Como admin quiero lenguaje natural con un LLM | Decisión del equipo: chatbot por reglas + BD | C | 5 | ⛔ |

## ÉPICA 12 — Interfaz y experiencia

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-12.1 | Página de inicio pública | Buscador, ofertas vigentes con cuenta regresiva, paquetes destacados, destinos y llamado a operadores. Los testimonios no se incluyen porque el enunciado no define un módulo de reseñas y no se muestran opiniones inventadas | M | 5 | ✅ |
| HU-12.2 | Layout de panel con menú según rol | Menú lateral por permisos; menú móvil | M | 3 | ✅ |
| HU-12.3 | Componentes reutilizables | Tabla con paginación y búsqueda, campos con validación, modal de confirmación, alertas, tarjetas, indicador de carga (`frontend/src/components/ui.jsx`) | M | 5 | ✅ |
| HU-12.4 | Panel del cliente | Resumen, mis reservas, capacitaciones, perfil | M | 2 | ✅ |
| HU-12.5 | Panel del operador | KPIs propios, paquetes, salidas, hoteles, actividades, ofertas, reservas, cotizaciones, reportes | M | 3 | ✅ |
| HU-12.6 | Panel del administrador | KPIs globales y acceso a todos los módulos | M | 3 | ✅ |
| HU-12.7 | Responsive y accesibilidad básica | Probado en móvil y escritorio; etiquetas y mensajes de error accesibles (`role="alert"`) | M | 2 | ✅ |

## ÉPICA 13 — Calidad y documentación

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-13.1 | Pruebas funcionales del backend | **98 pruebas pytest pasan sobre PostgreSQL (cobertura 90 %) + 15 pruebas Vitest del frontend** (usuarios 9, catálogo 8, reservas 12, pagos 6, capacitaciones 5, reportes 10, turismo 48) | M | 3 | ✅ |
| HU-13.2 | Pruebas de seguridad | Acceso entre roles y entre operadores, privacidad de reservas, firma de Wompi; HTTPS, HSTS y cookies seguras en producción | M | 2 | ✅ |
| HU-13.3 | Documentación | README (arquitectura, instalación, despliegue, variables), Swagger, [diagrama ER de SIGOT](MODELO_DATOS_SIGOT.md), [diagrama ER de turismo](diagrama_er_turismo.png), [casos de uso](CASOS_DE_USO.md), [manual de usuario](MANUAL_USUARIO.md) y [API de turismo](API_TURISMO.md) | M | 3 | ✅ |

## ÉPICA 14 — Turismo de naturaleza Madrevieja Videles (modelo de BD v2)

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-14.1 | Como equipo quiero la base de datos del modelo v2 en Supabase | `backend/scripts/supabase_turismo_madrevieja.sql`: esquema `turismo` con 58 tablas, llaves compuestas, CHECK, 2 vistas, 8 triggers, RLS con 107 políticas y datos de prueba; se carga solo con `cargar_esquema` | M | 5 | ✅ |
| HU-14.2 | Como admin quiero administrar los catálogos y la división territorial | 24 catálogos, departamentos, municipios, corregimientos y veredas (API y panel; permiso `turismo.catalogos`) | M | 3 | ✅ |
| HU-14.3 | Como operador quiero registrar prestadores turísticos | Personas, prestadores (con validación de municipio, corregimiento y vereda), canales de contacto, respaldos legales, oferta complementaria y banco fotográfico | M | 3 | ✅ |
| HU-14.4 | Como operador quiero diligenciar la ficha técnica del recorrido | Pestañas: ubicación, caracterización y condición comercial (1:1); estaciones, tarifas, momentos y articulaciones; 13 relaciones (aliados, ejes, accesos, temporadas, públicos, servicios, talento, equipamiento, sostenibilidad, emergencias, riesgos, requisitos legales y alistamiento) | M | 8 | ✅ |
| HU-14.5 | Como operador quiero publicar un recorrido solo cuando esté completo | Nace en BORRADOR; **Publicar** exige las 3 fichas, ≥1 tarifa y ≥1 estación; avance de alistamiento en % | M | 3 | ✅ |
| HU-14.6 | Como visitante quiero conocer y cotizar recorridos | Sitio **Naturaleza**: portafolio con búsqueda y orden, ficha pública (sin secciones privadas), cotizador que valida el tamaño del grupo y muestra total y anticipo | M | 5 | ✅ |
| HU-14.7 | Como operador quiero validar los instrumentos diligenciados | Diligenciamientos con declaración de veracidad; **Validar** exige una persona distinta de quien elaboró | M | 2 | ✅ |
| HU-14.8 | Como equipo quiero los mismos permisos en la API y en Supabase | Permisos `turismo.gestionar` (operador y admin) y `turismo.catalogos` (admin), equivalentes a las políticas RLS; errores de la BD traducidos al formato SIGOT | M | 2 | ✅ |
| HU-14.9 | Como equipo quiero pruebas del módulo | 48 pruebas: seguridad, CRUD, reglas, panel y formularios oficiales (`backend/tests/turismo/`) | M | 3 | ✅ |
| HU-14.10 | Como PST quiero diligenciar en la web el **Formulario de Portafolio FRM-POR-MV-02** igual al de Word | Encabezado con código y versión, bloques A–D y preguntas 1–20 con sus casillas; se guarda en una sola transacción en prestador, respaldos, canales, recorrido, momentos, servicios, tarifas, ofertas, fotos y diligenciamiento; borrador o «diligenciado» según la declaración de veracidad; validación en frontend y API; imprimible/PDF (`/panel/turismo/formularios/portafolio`) | M | 5 | ✅ |
| HU-14.11 | Como PST quiero diligenciar en la web la **Ficha Técnica FT-TN-MV-01** igual a la de Word | Secciones 1–6: identificación y aliados, caracterización y capacidad de carga, tabla de estaciones del guion, logística y talento, matriz de riesgos A/M/B con medidas sugeridas, requisitos legales, directorio de emergencia, sostenibilidad, tarifas por grupo, políticas y alistamiento; deja el recorrido listo para publicar (`/panel/turismo/formularios/ficha-tecnica`) | M | 5 | ✅ |
| HU-14.12 | Como equipo quiero el proyecto enfocado en el **Valle del Cauca** | Datos demo regionales (Cali, Juanchaco y Ladrilleros, San Cipriano, Ginebra, Buga, Lago Calima, El Cerrito, Roldanillo, Farallones, Madrevieja Videles), textos del sitio y los 42 municipios del Valle con código DANE (`backend/scripts/valle_del_cauca_territorio.sql`, idempotente) | S | 4 | ✅ |

## ÉPICA 15 — DevOps: contenedores, integración y despliegue continuos, gestión Scrum

| ID | Historia | Criterios cumplidos / evidencia | Prio | Pts | Estado |
|---|---|---|---|---|---|
| HU-15.1 | Como desarrollador quiero levantar todo el entorno con Docker Compose | `docker-compose.yml` (desarrollo: PostgreSQL 16 + API con recarga + Vite) y `docker-compose.prod.yml` (imágenes finales: Gunicorn y Nginx); `backend/Dockerfile` y `frontend/Dockerfile` multi-etapa; la BD se prepara sola (`docker/entrypoint.sh`). Verificado en GitHub Actions (job *Docker Compose*) | M | 5 | ✅ |
| HU-15.2 | Como equipo quiero validar el código con linters | Ruff (`backend/ruff.toml`: errores, estilo, imports, bugbear, Django) y ESLint 9 (`frontend/eslint.config.js`: React y hooks); 0 hallazgos | M | 3 | ✅ |
| HU-15.3 | Como equipo quiero pruebas automáticas con reportes | pytest + pytest-cov (98 pruebas, 90 % de cobertura, reporte JUnit y XML) y Vitest en el frontend (15 pruebas) | M | 3 | ✅ |
| HU-15.4 | Como equipo quiero un pipeline CI/CD | `.github/workflows/ci-cd.yml`: linter → pruebas → Docker Compose → GHCR → Render → verificación de salud; artefactos con reportes y resumen en cada ejecución. 8 etapas en verde en GitHub Actions | M | 5 | ✅ |
| HU-15.5 | Como equipo quiero publicar las imágenes en GHCR | `ghcr.io/jorgecastillo777/sigot-api` y `sigot-web` con etiquetas `latest` y `sha-<commit>` desde el pipeline. Publicadas y públicas en GHCR | M | 3 | ✅ |
| HU-15.6 | Como evaluador quiero el entorno de producción en Render | `render.yaml`: `sigot-api` (imagen de GHCR) y `sigot-web` (sitio estático); despliegue por deploy hooks solo si pasan las pruebas. Blueprint creado; secretos `RENDER_DEPLOY_HOOK_*` y variables `API_URL`/`WEB_URL` en GitHub; health check OK | M | 5 | ✅ |
| HU-15.7 | Como Scrum Master quiero gestionar el proyecto en GitHub Projects | Workflow `gestion-proyecto.yml` crea etiquetas, sprints (milestones), épicas e historias como issues con sub-issues; plantillas de issues y PR; guía del tablero en `docs/scrum/GITHUB_PROJECTS.md` | M | 3 | 🟡 |
| HU-15.8 | Como Product Owner quiero la documentación Scrum | `docs/scrum/`: roles, plan de sprints, actas de planeación, revisión y retrospectiva por sprint, registro de reuniones y acuerdos | M | 3 | ✅ |

---

## Pasos del equipo para la entrega (requieren sus cuentas)

1. Subir el proyecto a GitHub (activa el pipeline `.github/workflows/ci-cd.yml`) y ejecutar el workflow **Gestión del proyecto** para crear el tablero.
2. Supabase: ejecutar `backend/scripts/supabase_turismo_madrevieja.sql` en el SQL Editor (el territorio del Valle lo agrega solo el despliegue) y copiar la cadena **Session pooler** en `DATABASE_URL`. Guía detallada: [`GUIA_DESPLIEGUE.md`](GUIA_DESPLIEGUE.md).
3. Desplegar en Render (**New → Blueprint**, `render.yaml`: API desde GHCR y frontend estático) y poner los deploy hooks como secretos del repositorio (`RENDER_DEPLOY_HOOK_API`, `RENDER_DEPLOY_HOOK_WEB`).
4. Crear cuentas de Cloudinary, Brevo y Wompi (sandbox) y poner sus llaves en `sigot-api` (pasos en el README).
5. Probar en la URL pública y abrirla unos minutos antes de la sustentación (el plan gratis de Render se duerme).

## Definición de Hecho (DoD)

API con permisos, validaciones y prueba automática; pantalla funcional sin botones vacíos; formulario validado en frontend y backend; responsive; datos en `seed_demo`; pasa linter y pruebas en GitHub Actions; imagen publicada en GHCR; desplegado en Render y probado en la URL pública.
