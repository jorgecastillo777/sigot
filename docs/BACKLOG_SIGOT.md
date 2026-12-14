# SIGOT — Sistema Integral de Gestión para Operadores Turísticos
## Análisis, arquitectura y Product Backlog (v2 — decisiones confirmadas)

> Documento de análisis previo, tal como exige el enunciado (sección 10: *"Primero presenta la arquitectura, los requerimientos, las entidades de la base de datos y la propuesta de interfaces para validar"*).
>
> **Decisiones confirmadas con el equipo:** React + Tailwind CSS (frontend) y API Django REST (backend) desplegados en Render · moneda COP · reserva grupal desde **6 personas** · capacitaciones para **operadores y clientes** · recuperación de contraseña con **correo real** (API de Brevo, porque Render gratis bloquea SMTP) · **pasarela de pagos Wompi** (ambiente sandbox) · chatbot por reglas + base de datos + WhatsApp · entrega en menos de 1 semana.

---

## 1. Resumen del análisis del enunciado

| Aspecto | Lo que pide el profesor | Implicación técnica |
|---|---|---|
| 11 módulos | Usuarios/roles, destinos, paquetes, ofertas, itinerarios, hoteles/actividades, reservas, seguros, capacitaciones, reportes, chatbot | 11 *apps* Django + API REST |
| 4 roles | Administrador, Operador turístico, Cliente, Visitante (anónimo) | Permisos por rol en backend **y** rutas protegidas en frontend |
| Base relacional | 16 entidades mínimas, PK/FK, restricciones, sin duplicados | PostgreSQL en Render + migraciones Django |
| Seguridad | Contraseñas seguras, autorización por rol, datos personales, validaciones, errores | Hash PBKDF2/Argon2 de Django, JWT, validadores, HTTPS de Render |
| Reportes | Filtros por fecha, exportar **PDF y Excel** | `reportlab` + `openpyxl` (sin dependencias de sistema → compatibles con Render) |
| Chatbot | FAQ, destinos, paquetes, precios, **contacto por WhatsApp** | Endpoint que consulta la BD + enlace `wa.me` del operador |
| UI | Responsive, paneles por rol, gráficos, confirmaciones | SPA con layout por rol + gráficas |
| Regla clave | *"No crees botones sin funcionalidad real"*, *"datos de prueba"* | Comando `seed_demo` con datos realistas; cada botón cubierto por una historia |
| Evaluación | Muy enfocada en **despliegues** | Desplegar desde el día 1, despliegue automático en cada `push`, `render.yaml` (Infraestructura como código) |

**Requisito implícito detectado:** el rol *Operador* debe "generar cotizaciones", pero la entidad **Cotización** no aparece en la lista de la sección 7. La agrego al modelo (se convierte en reserva al aceptarse).
**Otro implícito:** "configurar / consultar disponibilidad" exige una entidad de **Salidas (fechas con cupos)** por paquete; sin ella no se puede controlar sobreventa.

---

## 2. Arquitectura propuesta (recomendada)

```
┌──────────────────────────┐   HTTPS/JSON (JWT)   ┌───────────────────────────┐
│  FRONTEND (tu parte)     │ ───────────────────▶ │  BACKEND Django + DRF      │
│  React + Vite            │                      │  /api/v1/...               │
│  Render: Static Site     │ ◀─────────────────── │  Swagger: /api/docs/       │
│  sigot-web.onrender.com  │                      │  Admin:  /admin/           │
└──────────────────────────┘                      │  Render: Web Service       │
                                                  │  (gunicorn + whitenoise)   │
                                                  └─────────────┬─────────────┘
                                                                │
                                   ┌────────────────────────────┼───────────────┐
                                   ▼                            ▼               ▼
                           PostgreSQL (Render)       Cloudinary (imágenes)  Email API
                                                                           (recuperar clave)
```

### Stack
| Capa | Tecnología | Por qué |
|---|---|---|
| Backend | Python 3.12, **Django 5**, **Django REST Framework** | Admin gratis, ORM, seguridad de serie |
| Auth | `djangorestframework-simplejwt` | Login por token para la SPA |
| Documentación API | `drf-spectacular` (Swagger/OpenAPI) | Se ve muy bien en la evaluación |
| Filtros | `django-filter` | Búsquedas y filtros por fecha |
| BD | PostgreSQL (Render) / SQLite en local | Relacional, exigida |
| Archivos | Cloudinary (`django-cloudinary-storage`) | **El disco de Render es efímero**: las imágenes subidas se borran en cada despliegue |
| Reportes | `openpyxl` (Excel), `reportlab` (PDF) | Puro Python, sin librerías del sistema |
| Producción | `gunicorn`, `whitenoise`, `dj-database-url`, `django-cors-headers`, `python-decouple` | Estándar para Render |
| Frontend | React + Vite, React Router, Axios, Tailwind CSS, Recharts | Rápido de construir, despliegue estático gratis |
| Calidad | `pytest-django`, GitHub Actions (tests en cada push) | Evidencia de pruebas |

### Despliegue en Render (`render.yaml`, un solo Blueprint)
- **sigot-db** — PostgreSQL.
- **sigot-api** — Web Service Python.
  Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
  Start: `gunicorn core.wsgi:application`
- **sigot-web** — Static Site. Build: `npm ci && npm run build`, publish `dist`, regla rewrite `/* → /index.html`.
- Variables de entorno: `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CLOUDINARY_URL`, `VITE_API_URL`.
- Despliegue automático al hacer `push` a `main`.

**Puntos de cuidado del plan gratuito de Render** (verifica condiciones actuales en render.com/pricing):
1. El Web Service gratis se "duerme" tras ~15 min sin tráfico; la primera petición tarda ~1 min → abrir la URL unos minutos antes de la sustentación.
2. La PostgreSQL gratis **caduca a los 30 días** → crearla cerca de la fecha de entrega o tener el `seed_demo` listo para recrearla en 2 minutos.
3. El plan gratis no tiene *pre-deploy command* → `migrate` va en el build.
4. El envío de correo por SMTP puede estar limitado en instancias gratis → **confirmado: API HTTP de Brevo** (django-anymail).

---

## 3. Roles y matriz de permisos

| Recurso | Visitante | Cliente | Operador | Admin |
|---|---|---|---|---|
| Ver destinos, paquetes, ofertas, chatbot | ✅ | ✅ | ✅ | ✅ |
| Registrarse / perfil propio | Registro | ✅ | ✅ | ✅ |
| Solicitar reserva / ver mis reservas | ❌ | ✅ propias | — | ✅ |
| CRUD paquetes, itinerarios, actividades | ❌ | ❌ | ✅ **solo los suyos** | ✅ todos |
| CRUD hoteles | ❌ | ❌ | ✅ suyos | ✅ |
| Consultar/gestionar reservas de sus paquetes | ❌ | ❌ | ✅ | ✅ |
| Generar cotizaciones | ❌ | ❌ | ✅ | ✅ |
| CRUD destinos y categorías | ❌ | ❌ | ❌ (propone) | ✅ |
| Ofertas y promociones | ❌ | ❌ | ✅ sobre sus paquetes | ✅ |
| Seguros | ❌ | Ver/elegir | Asociar a paquetes | ✅ CRUD |
| Capacitaciones | ❌ | ❌ | Inscribirse / ver historial | ✅ CRUD + asistencia |
| Reportes | ❌ | ❌ | De sus paquetes | ✅ globales |
| Usuarios y roles | ❌ | ❌ | ❌ | ✅ |

---

## 4. Modelo de datos (entidades y relaciones)

```
Rol 1──N Usuario 1──1 OperadorTuristico
Categoria 1──N Destino 1──N ImagenDestino
Destino 1──N Hotel 1──N TarifaHotel
Destino 1──N Actividad
OperadorTuristico 1──N Paquete
Paquete N──M Destino            (PaqueteDestino)
Paquete N──M Hotel              (PaqueteHotel: noches)
Paquete N──M Actividad          (PaqueteActividad)
Paquete 1──N ImagenPaquete
Paquete 1──N SalidaPaquete      (fecha_salida, cupos_totales, cupos_disponibles)
Oferta  N──M Paquete
Paquete 1──1 Itinerario 1──N ItinerarioDia 1──N ItinerarioItem (→ Actividad / Hotel opcional)
Usuario(cliente) 1──N Reserva N──1 SalidaPaquete
Reserva 1──N Viajero
Reserva 1──N HistorialEstadoReserva
Seguro N──M Paquete             (seguros sugeridos)
Viajero N──M Seguro             (SeguroViajero: costo_aplicado)
OperadorTuristico 1──N Cotizacion ──0..1 Reserva
Capacitacion 1──N Participante N──1 Usuario   (asistio: bool)
Usuario 1──N ReporteGenerado
FAQ (preguntas del chatbot)  ·  ConversacionChatbot (log, opcional)
```

### Campos clave y restricciones
| Entidad | Campos principales | Restricciones |
|---|---|---|
| **Usuario** (custom, login por email) | email, nombres, apellidos, tipo_doc, num_doc, telefono, foto, rol_id, is_active | email único; (tipo_doc,num_doc) único |
| **Rol** | codigo (ADMIN/OPERADOR/CLIENTE), nombre, descripcion | codigo único |
| **OperadorTuristico** | usuario_id, razon_social, nit, rnt, whatsapp, logo, descripcion, aprobado | nit único; 1:1 con usuario |
| **Categoria** | nombre, descripcion, icono | nombre único |
| **Destino** | nombre, slug, categoria_id, descripcion, ciudad, departamento, pais, latitud, longitud, activo | slug único |
| **Hotel** | nombre, destino_id, operador_id, estrellas(1-5), direccion, telefono, activo | estrellas CHECK 1–5 |
| **TarifaHotel** | hotel_id, tipo_habitacion, capacidad, precio_noche, temporada, disponible | precio > 0 |
| **Actividad** | nombre, destino_id, operador_id, descripcion, precio, duracion_min, hora_inicio, cupo_max | precio ≥ 0 |
| **Paquete** | operador_id, nombre, slug, descripcion, precio_persona, duracion_dias, noches, cupo_min, cupo_max, estado(BORRADOR/PUBLICADO/INACTIVO), destacado | noches = días−1 (validación); precio > 0 |
| **SalidaPaquete** | paquete_id, fecha_salida, cupos_totales, cupos_disponibles | cupos_disponibles ≥ 0; (paquete, fecha) único |
| **Oferta** | titulo, tipo(PORCENTAJE/VALOR), valor, fecha_inicio, fecha_fin, activa, destacada | fecha_fin ≥ fecha_inicio; % ≤ 100 |
| **Itinerario / Dia / Item** | dia: numero, titulo, hotel_id · item: hora_inicio, duracion_min, actividad_id?, lugar, descripcion | (itinerario, numero) único; numero ≤ duracion_dias |
| **Reserva** | codigo, cliente_id, salida_id, tipo(INDIVIDUAL/GRUPAL), nombre_grupo, num_personas, subtotal, descuento, total_seguros, total, estado, observaciones, creada | codigo único; GRUPAL ⇒ num_personas ≥ N (p. ej. 6) |
| **Viajero** | reserva_id, nombres, apellidos, tipo_doc, num_doc, fecha_nac, telefono, es_titular | (reserva, num_doc) único |
| **Seguro** | nombre, aseguradora, cobertura, tipo_cobro(POR_PERSONA/POR_DIA), costo, activo | costo ≥ 0 |
| **Cotizacion** | operador_id, paquete_id, salida_id, nombre_cliente, email, telefono, num_personas, total, vigencia_hasta, estado, reserva_id? | |
| **Capacitacion** | titulo, descripcion, instructor, modalidad(PRESENCIAL/VIRTUAL), lugar_o_enlace, fecha, hora_inicio, hora_fin, cupo | hora_fin > hora_inicio |
| **Participante** | capacitacion_id, usuario_id, fecha_inscripcion, asistio | (capacitacion, usuario) único |
| **ReporteGenerado** | tipo, filtros(JSON), formato(PDF/XLSX), generado_por, fecha | |

**Regla de cálculo automático de la reserva:**
`subtotal = precio_persona × num_personas` → `descuento = mejor oferta vigente` → `total_seguros = Σ costo seguro × viajero (× días si POR_DIA)` → `total = subtotal − descuento + total_seguros`. Se calcula **en el backend** (el frontend solo muestra la previsualización) y al crear la reserva se apartan los cupos dentro de una transacción (`select_for_update`) para evitar sobreventa.

**Estados de la reserva:** `PENDIENTE → CONFIRMADA → PAGADA → COMPLETADA` (con pago en línea aprobado pasa directo de PENDIENTE a PAGADA). `CANCELADA` desde PENDIENTE/CONFIRMADA (cliente u operador) o desde PAGADA (solo operador); al cancelar se devuelven los cupos. Cada cambio queda en `HistorialEstadoReserva`.

---

## 5. Requisitos no funcionales

| ID | Requisito | Cómo se cumple |
|---|---|---|
| RNF-01 | Contraseñas seguras | Hash de Django + validadores (mín. 8, no comunes, no numéricas) |
| RNF-02 | Autenticación y autorización | JWT (access 30 min / refresh 1 día) + permisos DRF por rol y por propietario |
| RNF-03 | Protección de datos personales | HTTPS, `SECURE_*` en producción, el cliente solo ve sus datos, aviso de tratamiento de datos (Ley 1581 si es Colombia) en el registro |
| RNF-04 | Validación de formularios | Doble: frontend (mensajes inmediatos) + serializers DRF (fuente de verdad) |
| RNF-05 | Manejo de errores | Formato de error JSON uniforme, páginas 404/500 en frontend, *toasts* |
| RNF-06 | Rendimiento | Paginación, `select_related/prefetch_related`, índices en FK y fechas |
| RNF-07 | Responsive | Diseño mobile-first, probado a 375 px, 768 px y 1366 px |
| RNF-08 | Mantenibilidad | Una app Django por módulo, código documentado, Swagger, README |
| RNF-09 | Despliegue continuo | `render.yaml`, auto-deploy en `main`, tests en GitHub Actions |
| RNF-10 | Datos de prueba | `python manage.py seed_demo` con usuarios de cada rol y catálogo realista |

---

## 6. Product Backlog

Prioridad MoSCoW: **M** = Must (sin esto no se aprueba) · **S** = Should · **C** = Could. Puntos (Pts) en escala Fibonacci. Cada historia incluye backend (API + pruebas) y frontend (pantallas).

### ÉPICA 0 — Infraestructura y despliegue (lo primero, porque se evalúa)
| ID | Historia | Criterios de aceptación | Prio | Pts |
|---|---|---|---|---|
| HU-00.1 | Como equipo quiero un repositorio con backend y frontend separados | Monorepo `backend/` + `frontend/`, `.gitignore`, `.env.example`, README con pasos | M | 2 |
| HU-00.2 | Como equipo quiero el proyecto Django configurado por entornos | `settings` con `python-decouple`, SQLite en local, Postgres por `DATABASE_URL` | M | 3 |
| HU-00.3 | Como evaluador quiero ver la app desplegada desde el día 1 | `render.yaml` con BD + API + Static Site; `/api/health/` responde 200; frontend carga | M | 5 |
| HU-00.4 | Como equipo quiero despliegue continuo | Cada push a `main` redespliega; GitHub Actions corre tests antes | M | 3 |
| HU-00.5 | Como desarrollador quiero documentación interactiva de la API | Swagger en `/api/docs/` | M | 1 |
| HU-00.6 | Como evaluador quiero datos de prueba | `seed_demo`: 1 admin, 2 operadores, 3 clientes, 8 destinos, 10 paquetes, reservas, etc. | M | 3 |
| HU-00.7 | Como equipo quiero imágenes persistentes | Cloudinary configurado; las imágenes sobreviven a un redeploy | M | 2 |

### ÉPICA 1 — Usuarios y roles (Módulo 1)
| ID | Historia | Criterios de aceptación | Prio | Pts |
|---|---|---|---|---|
| HU-01.1 | Como visitante quiero registrarme como cliente | Email único, contraseña validada, aceptación de tratamiento de datos; queda con rol CLIENTE | M | 3 |
| HU-01.2 | Como usuario quiero iniciar y cerrar sesión | Login por email → JWT; redirección al panel según rol; logout invalida refresh | M | 3 |
| HU-01.3 | Como usuario quiero editar mi perfil y cambiar mi contraseña | Valida contraseña actual; foto opcional | M | 2 |
| HU-01.4 | Como usuario quiero recuperar mi contraseña | Email con token de un solo uso y vigencia de 1 h; mensaje neutro si el email no existe | M | 3 |
| HU-01.5 | Como admin quiero administrar usuarios | Tabla con búsqueda/filtro por rol, crear, editar, activar/desactivar (no se borra físicamente) | M | 3 |
| HU-01.6 | Como admin quiero asignar roles y permisos | Cambiar rol de un usuario; ver permisos por rol | M | 2 |
| HU-01.7 | Como operador quiero registrar los datos de mi empresa | Razón social, NIT, RNT, WhatsApp, logo; el admin aprueba al operador | M | 3 |
| HU-01.8 | Como sistema quiero controlar el acceso por rol | Endpoints devuelven 401/403; rutas del frontend protegidas; menú según rol | M | 3 |

### ÉPICA 2 — Destinos turísticos (Módulo 2)
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-02.1 | Como admin quiero gestionar categorías | CRUD; no se borra una categoría con destinos | M | 1 |
| HU-02.2 | Como admin quiero registrar/editar/eliminar destinos | Nombre, categoría, descripción, ubicación (lat/lng), activo; confirmación al eliminar | M | 3 |
| HU-02.3 | Como admin quiero subir varias imágenes por destino | Máx. 5 MB, jpg/png/webp, imagen principal | M | 2 |
| HU-02.4 | Como visitante quiero explorar destinos | Listado en tarjetas, filtro por categoría, búsqueda por texto, paginación | M | 3 |
| HU-02.5 | Como visitante quiero ver el detalle de un destino | Galería, descripción, mapa (Leaflet/OpenStreetMap), paquetes que lo incluyen | M | 3 |

### ÉPICA 3 — Hoteles y actividades (Módulo 6)
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-06.1 | Como operador/admin quiero registrar hoteles | CRUD, destino, estrellas 1–5 | M | 2 |
| HU-06.2 | Como operador quiero administrar tarifas y disponibilidad de hotel | Tipo de habitación, capacidad, precio por noche, disponible | M | 3 |
| HU-06.3 | Como operador quiero registrar actividades | Precio, horario, duración, cupo, descripción, destino | M | 2 |
| HU-06.4 | Como operador quiero asociar hoteles y actividades a paquetes | Desde el formulario del paquete (ver HU-03.2) | M | — |

### ÉPICA 4 — Paquetes turísticos (Módulo 3)
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-03.1 | Como operador quiero crear paquetes | Nombre, descripción, precio/persona, días/noches, cupo min/max, estado BORRADOR | M | 3 |
| HU-03.2 | Como operador quiero asociar destinos, hoteles (con noches) y actividades | Selectores múltiples; solo elementos activos | M | 5 |
| HU-03.3 | Como operador quiero configurar disponibilidad (salidas) | Fechas de salida con cupos; no fechas pasadas | M | 3 |
| HU-03.4 | Como operador quiero subir imágenes del paquete | Galería con portada | M | 2 |
| HU-03.5 | Como operador quiero publicar/despublicar, editar y eliminar | No se elimina un paquete con reservas (solo se inactiva) | M | 2 |
| HU-03.6 | Como visitante quiero buscar y filtrar paquetes | Por destino, rango de precio, duración, fecha; orden por precio | M | 3 |
| HU-03.7 | Como visitante quiero ver el detalle del paquete | Galería, itinerario día a día, hoteles, actividades, precio con oferta, próximas salidas, botón Reservar | M | 3 |

### ÉPICA 5 — Ofertas y promociones (Módulo 4)
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-04.1 | Como operador/admin quiero crear ofertas | Tipo % o valor fijo, fechas inicio/fin, paquetes asociados | M | 3 |
| HU-04.2 | Como sistema quiero aplicar el descuento automáticamente | Solo si está vigente hoy; si hay varias, aplica la mejor | M | 2 |
| HU-04.3 | Como visitante quiero ver paquetes destacados y ofertas en el inicio | Carrusel/sección "Ofertas" con precio tachado y cuenta regresiva | M | 2 |
| HU-04.4 | Como admin quiero administrar promociones disponibles | Activar/desactivar, listar vigentes, vencidas y futuras | S | 1 |

### ÉPICA 6 — Itinerarios (Módulo 5)
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-05.1 | Como operador quiero crear el itinerario de un paquete | Días generados según la duración del paquete | M | 3 |
| HU-05.2 | Como operador quiero organizar actividades por día y horario | Ítems con hora, duración, actividad o lugar; sin solapamientos en el mismo día | M | 5 |
| HU-05.3 | Como operador quiero asociar el hotel de cada noche | Solo hoteles del paquete | M | 1 |
| HU-05.4 | Como usuario quiero consultar el itinerario | Línea de tiempo por día, vista imprimible | M | 2 |

### ÉPICA 7 — Reservas (Módulo 7) — núcleo del negocio
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-07.1 | Como cliente quiero consultar disponibilidad | Ver salidas con cupos; no se ofrece salida sin cupo | M | 2 |
| HU-07.2 | Como cliente quiero solicitar una reserva individual | Asistente por pasos: salida → viajeros → seguros → resumen → confirmar | M | 5 |
| HU-07.3 | Como cliente/operador quiero registrar una reserva grupal | Nombre del grupo, 6 personas o más, lista de viajeros | M | 3 |
| HU-07.4 | Como sistema quiero calcular los valores automáticamente | Subtotal, descuento, seguros, total; recalculado en backend | M | 3 |
| HU-07.5 | Como operador quiero gestionar el estado de la reserva | Transiciones válidas; historial; al cancelar se devuelven cupos | M | 3 |
| HU-07.6 | Como cliente quiero consultar mis reservas | Lista con estado, detalle, cancelar si está PENDIENTE | M | 2 |
| HU-07.7 | Como operador/admin quiero consultar el historial de reservas | Filtros por estado, fecha, paquete, cliente | M | 2 |
| HU-07.8 | Como operador quiero generar cotizaciones | Formulario → PDF de cotización con vigencia; convertir en reserva | S | 5 |
| HU-07.9 | Como cliente quiero un comprobante de reserva | PDF descargable con código | C | 2 |

### ÉPICA 8 — Seguros de viajeros (Módulo 8)
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-08.1 | Como admin quiero registrar seguros | Nombre, aseguradora, cobertura, costo, tipo de cobro | M | 2 |
| HU-08.2 | Como operador quiero asociar seguros sugeridos a mis paquetes | M:N | M | 1 |
| HU-08.3 | Como cliente quiero elegir seguro por viajero al reservar | Se suma al total | M | 2 |
| HU-08.4 | Como operador quiero consultar los seguros de cada reserva | Visible en el detalle de la reserva | M | 1 |

### ÉPICA 9 — Capacitaciones (Módulo 9)
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-09.1 | Como admin quiero registrar capacitaciones | Título, instructor, modalidad, lugar/enlace, fecha, horario, cupo | M | 2 |
| HU-09.2 | Como admin quiero registrar participantes | Agregar operadores/usuarios; respeta cupo; sin duplicados | M | 2 |
| HU-09.3 | Como admin quiero gestionar asistencia | Lista con check de asistencia y % de asistencia | M | 2 |
| HU-09.4 | Como operador quiero ver e inscribirme a capacitaciones y mi historial | Próximas / pasadas, asistió sí/no | S | 2 |

### ÉPICA 10 — Reportes administrativos (Módulo 10)
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-10.1 | Como admin quiero un dashboard con KPIs | Reservas del mes, ingresos, clientes nuevos, ocupación; gráficas | M | 3 |
| HU-10.2 | Como admin quiero reporte de reservas | Filtro por rango de fechas y estado | M | 2 |
| HU-10.3 | Como admin quiero consultar ingresos | Por mes / por operador / por paquete (solo reservas PAGADAS/COMPLETADAS) | M | 2 |
| HU-10.4 | Como admin quiero ver los paquetes más vendidos | Top 10 con gráfica de barras | M | 2 |
| HU-10.5 | Como admin quiero reporte de clientes | Reservas y gasto por cliente | M | 2 |
| HU-10.6 | Como admin quiero estadísticas de actividades | Actividades más incluidas/reservadas | S | 2 |
| HU-10.7 | Como admin quiero exportar a PDF y Excel | Cada reporte tiene botones PDF y XLSX funcionales; se registra en ReporteGenerado | M | 5 |
| HU-10.8 | Como operador quiero ver los reportes de mis paquetes | Mismos reportes filtrados por su operador | S | 2 |

### ÉPICA 11 — Chatbot (Módulo 11)
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-11.1 | Como admin quiero administrar preguntas frecuentes | CRUD de FAQ con palabras clave | M | 2 |
| HU-11.2 | Como visitante quiero preguntar al chatbot | Burbuja flotante en todas las páginas; responde FAQ por palabras clave | M | 3 |
| HU-11.3 | Como visitante quiero que el chatbot me informe destinos, paquetes y precios | Consulta la BD en vivo ("paquetes a Cali", "precio de…") con tarjetas y enlaces | M | 5 |
| HU-11.4 | Como visitante quiero contactar al operador por WhatsApp | Botón `wa.me/<número>?text=` con mensaje prellenado del paquete | M | 1 |
| HU-11.5 | Como visitante quiero botones de respuesta rápida | Menú: Destinos / Ofertas / Paquetes / Hablar con un asesor | S | 1 |
| HU-11.6 | Como admin quiero que el chatbot entienda lenguaje natural | Integración con un LLM (opcional, si hay tiempo y API key) | C | 5 |

### ÉPICA 12 — Interfaz y experiencia (Sección 5) — tu parte principal
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-12.1 | Página de inicio pública | Hero con buscador, destinos destacados, ofertas, paquetes, testimonios, footer | M | 5 |
| HU-12.2 | Layout de panel con menú lateral según rol | Sidebar colapsable en móvil, cabecera con usuario | M | 3 |
| HU-12.3 | Componentes reutilizables | Tabla con paginación/búsqueda, formulario con validación, modal de confirmación, toasts, tarjetas, carga (skeleton) | M | 5 |
| HU-12.4 | Panel del cliente | Mis reservas, perfil, próximos viajes | M | 2 |
| HU-12.5 | Panel del operador | KPIs propios, paquetes, reservas, cotizaciones | M | 3 |
| HU-12.6 | Panel del administrador | KPIs globales y accesos a todos los módulos | M | 3 |
| HU-12.7 | Responsive y accesibilidad básica | Pruebas en 3 tamaños; contraste; etiquetas en formularios | M | 2 |

### ÉPICA 13 — Calidad y documentación (Sección 8)
| ID | Historia | Criterios | Prio | Pts |
|---|---|---|---|---|
| HU-13.1 | Pruebas funcionales del backend | Tests de auth, permisos, cálculo de reserva, cupos | M | 3 |
| HU-13.2 | Pruebas de seguridad | Acceso cruzado entre operadores bloqueado, IDOR, CORS, `check --deploy` sin alertas | M | 2 |
| HU-13.3 | Documentación | README, diagrama ER, casos de uso, manual de usuario corto, guía de despliegue | M | 3 |

**Total aproximado:** ~250 puntos. Las historias **C** (Could) se sacrifican primero si el tiempo aprieta.

---

## 7. Plan de ejecución — entrega en MENOS DE 1 SEMANA

Decisiones confirmadas: **React + API Django**, backend lo hacemos entre los dos (yo lo construyo), chatbot **por reglas + BD + WhatsApp**.
Estrategia: el **backend completo de los 11 módulos va primero (días 1–2)** para que tú puedas construir pantallas contra una API real y desplegada; solo historias **M**; las **S** si sobra tiempo; las **C** quedan fuera.

| Día | Backend (yo) | Frontend (tú, con mi ayuda) | Desplegado al final del día |
|---|---|---|---|
| **1** | Proyecto, modelos de los 11 módulos, migraciones, admin, auth JWT, roles, `render.yaml`, `seed_demo` | Instalar entorno, crear React + Vite, layouts, login, rutas por rol | API + Swagger + BD con datos de prueba en Render |
| **2** | Endpoints CRUD de todo, permisos por rol/propietario, cálculo de reservas, cupos, reportes PDF/Excel, chatbot | Home pública, destinos, paquetes, detalle | Catálogo público en línea |
| **3** | Tests, ajustes que pida el frontend | Paneles admin/operador: CRUD de destinos, hoteles, actividades, paquetes, ofertas, itinerarios | CRUD en producción |
| **4** | Correcciones | Reservas (asistente), seguros, mis reservas, capacitaciones | Flujo de reserva completo |
| **5** | `check --deploy`, seguridad | Dashboard + reportes + chatbot + responsive | Versión candidata |
| **6** | Documentación, diagrama ER | Pulido y pruebas en móvil | **Versión final congelada** |
| **7** | Reserva para imprevistos y ensayo de la sustentación | | |

Fuera de alcance por tiempo (salvo que sobre): HU-07.8 cotizaciones en PDF (se hace versión simple), HU-07.9, HU-10.6, HU-11.6.

**Definición de Hecho (DoD):** API con permisos + validaciones + test básico, pantalla funcional sin botones vacíos, responsive, datos en `seed_demo`, **desplegado en Render y probado en la URL pública**.

---

## 8. Estructura de carpetas propuesta

```
sigot/
├── render.yaml
├── .github/workflows/ci-cd.yml
├── backend/
│   ├── core/              (settings, urls, wsgi)
│   ├── apps/
│   │   ├── usuarios/      ├── destinos/     ├── paquetes/
│   │   ├── ofertas/       ├── itinerarios/  ├── servicios/ (hoteles, actividades)
│   │   ├── reservas/      ├── seguros/      ├── capacitaciones/
│   │   ├── reportes/      └── chatbot/
│   ├── core/              (permisos, paginación, errores, seed_demo)
│   ├── requirements.txt
│   └── manage.py
└── frontend/
    ├── src/
    │   ├── api/           (axios + servicios por módulo)
    │   ├── components/    (Table, FormField, ConfirmModal, Chatbot…)
    │   ├── layouts/       (PublicLayout, DashboardLayout)
    │   ├── pages/         (public/, cliente/, operador/, admin/)
    │   ├── context/       (AuthContext)
    │   └── routes/        (rutas protegidas por rol)
    └── vite.config.js
```
