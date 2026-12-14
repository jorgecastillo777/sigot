# Plan de sprints de SIGOT

Generado desde [`BACKLOG_FINAL_SIGOT.md`](../BACKLOG_FINAL_SIGOT.md) con `python scripts/generar_backlog_github.py`.
Cada sprint es un **milestone** en GitHub y cada historia un **issue** (sub-issue de su épica).
Sprints de 2 semanas (las fechas las fija el workflow **Gestión del proyecto** a partir de la fecha de inicio).

| Sprint | Objetivo | Épicas | Historias | Puntos | Puntos hechos |
|---|---|---|---|---|---|
| 0 | Análisis, diseño e infraestructura | 0, 13 | 11 | 28 | 18 |
| 1 | Usuarios, destinos y servicios | 1, 2, 3 | 17 | 41 | 41 |
| 2 | Paquetes, ofertas e itinerarios | 4, 5, 6 | 15 | 40 | 40 |
| 3 | Reservas, pagos y seguros | 7, 8 | 17 | 46 | 46 |
| 4 | Capacitaciones y reportes (chatbot retirado) | 9, 10, 11 | 18 | 45 | 28 |
| 5 | Turismo de naturaleza e interfaz | 12, 14 | 19 | 71 | 71 |
| 6 | DevOps y despliegue | 15 | 8 | 30 | 9 |
| **Total** | | | **105** | **301** | |

Velocidad de referencia: puntos hechos ÷ sprints cerrados. Use el gráfico **Insights → Burn up** del tablero de GitHub Projects.

### Sprint 0 - Análisis, diseño e infraestructura

**Objetivo:** Repositorio, entornos, modelo de datos en Supabase y base de calidad.

| Historia | Descripción | Pts | Estado |
|---|---|---|---|
| HU-00.1 | Como equipo quiero un repositorio con backend y frontend separados | 2 | ✅ Hecho |
| HU-00.2 | Como equipo quiero el proyecto configurado por entornos | 3 | ✅ Hecho |
| HU-00.3 | Como evaluador quiero ver la app desplegada | 5 | ⏳ Pendiente |
| HU-00.4 | Como equipo quiero despliegue continuo | 3 | 🟡 En progreso |
| HU-00.5 | Como desarrollador quiero documentación interactiva de la API | 1 | ✅ Hecho |
| HU-00.6 | Como evaluador quiero datos de prueba | 3 | ✅ Hecho |
| HU-00.8 | Como desarrollador quiero abrir el proyecto listo en VS Code | 1 | ✅ Hecho |
| HU-00.7 | Como equipo quiero imágenes persistentes | 2 | ⏳ Pendiente |
| HU-13.1 | Pruebas funcionales del backend | 3 | ✅ Hecho |
| HU-13.2 | Pruebas de seguridad | 2 | ✅ Hecho |
| HU-13.3 | Documentación | 3 | ✅ Hecho |
### Sprint 1 - Usuarios, destinos y servicios

**Objetivo:** Registro, roles y permisos; catálogo de destinos del Valle del Cauca, hoteles y actividades.

| Historia | Descripción | Pts | Estado |
|---|---|---|---|
| HU-01.1 | Como visitante quiero registrarme como cliente | 3 | ✅ Hecho |
| HU-01.2 | Como usuario quiero iniciar y cerrar sesión | 3 | ✅ Hecho |
| HU-01.3 | Como usuario quiero editar mi perfil y cambiar mi contraseña | 2 | ✅ Hecho |
| HU-01.4 | Como usuario quiero recuperar mi contraseña | 3 | ✅ Hecho |
| HU-01.5 | Como admin quiero administrar usuarios | 3 | ✅ Hecho |
| HU-01.6 | Como admin quiero asignar roles y permisos | 2 | ✅ Hecho |
| HU-01.7 | Como operador quiero registrar los datos de mi empresa | 3 | ✅ Hecho |
| HU-01.8 | Como sistema quiero controlar el acceso por rol | 3 | ✅ Hecho |
| HU-02.1 | Como admin quiero gestionar categorías | 1 | ✅ Hecho |
| HU-02.2 | Como admin quiero registrar, editar y eliminar destinos | 3 | ✅ Hecho |
| HU-02.3 | Como admin quiero subir varias imágenes por destino | 2 | ✅ Hecho |
| HU-02.4 | Como visitante quiero explorar destinos | 3 | ✅ Hecho |
| HU-02.5 | Como visitante quiero ver el detalle de un destino | 3 | ✅ Hecho |
| HU-06.1 | Como operador/admin quiero registrar hoteles | 2 | ✅ Hecho |
| HU-06.2 | Como operador quiero administrar tarifas y disponibilidad | 3 | ✅ Hecho |
| HU-06.3 | Como operador quiero registrar actividades | 2 | ✅ Hecho |
| HU-06.4 | Como operador quiero asociar hoteles y actividades a paquetes | 0 | ✅ Hecho |
### Sprint 2 - Paquetes, ofertas e itinerarios

**Objetivo:** Paquetes con salidas, ofertas vigentes e itinerarios por día.

| Historia | Descripción | Pts | Estado |
|---|---|---|---|
| HU-03.1 | Como operador quiero crear paquetes | 3 | ✅ Hecho |
| HU-03.2 | Como operador quiero asociar destinos, hoteles y actividades | 5 | ✅ Hecho |
| HU-03.3 | Como operador quiero configurar la disponibilidad | 3 | ✅ Hecho |
| HU-03.4 | Como operador quiero subir imágenes del paquete | 2 | ✅ Hecho |
| HU-03.5 | Como operador quiero publicar, editar y eliminar | 2 | ✅ Hecho |
| HU-03.6 | Como visitante quiero buscar y filtrar paquetes | 3 | ✅ Hecho |
| HU-03.7 | Como visitante quiero ver el detalle del paquete | 3 | ✅ Hecho |
| HU-04.1 | Como operador/admin quiero crear ofertas | 3 | ✅ Hecho |
| HU-04.2 | Como sistema quiero aplicar el descuento automáticamente | 2 | ✅ Hecho |
| HU-04.3 | Como visitante quiero ver ofertas y destacados en el inicio | 2 | ✅ Hecho |
| HU-04.4 | Como admin quiero administrar promociones | 1 | ✅ Hecho |
| HU-05.1 | Como operador quiero crear el itinerario de un paquete | 3 | ✅ Hecho |
| HU-05.2 | Como operador quiero organizar actividades por día y horario | 5 | ✅ Hecho |
| HU-05.3 | Como operador quiero asociar el hotel de cada noche | 1 | ✅ Hecho |
| HU-05.4 | Como usuario quiero consultar el itinerario | 2 | ✅ Hecho |
### Sprint 3 - Reservas, pagos y seguros

**Objetivo:** Reservas individuales y grupales, cotizaciones, pagos Wompi y seguros de viajero.

| Historia | Descripción | Pts | Estado |
|---|---|---|---|
| HU-07.1 | Como cliente quiero consultar disponibilidad | 2 | ✅ Hecho |
| HU-07.2 | Como cliente quiero solicitar una reserva individual | 5 | ✅ Hecho |
| HU-07.3 | Como cliente/operador quiero una reserva grupal | 3 | ✅ Hecho |
| HU-07.4 | Como sistema quiero calcular los valores automáticamente | 3 | ✅ Hecho |
| HU-07.5 | Como operador quiero gestionar el estado | 3 | ✅ Hecho |
| HU-07.6 | Como cliente quiero consultar mis reservas | 2 | ✅ Hecho |
| HU-07.7 | Como operador/admin quiero el historial de reservas | 2 | ✅ Hecho |
| HU-07.8 | Como operador quiero generar cotizaciones | 5 | ✅ Hecho |
| HU-07.9 | Como cliente quiero un comprobante de reserva | 2 | ✅ Hecho |
| HU-07.10 | *(nueva)* Como operador quiero registrar una reserva a nombre de un cliente | 5 | ✅ Hecho |
| HU-07.11 | *(nueva)* Como cliente quiero pagar en línea | 5 | ✅ Hecho |
| HU-07.12 | *(nueva)* Como operador quiero registrar un pago recibido | 1 | ✅ Hecho |
| HU-07.13 | *(nueva)* Como cliente quiero recibir notificaciones por correo | 2 | ✅ Hecho |
| HU-08.1 | Como admin quiero registrar seguros | 2 | ✅ Hecho |
| HU-08.2 | Como operador quiero asociar seguros a mis paquetes | 1 | ✅ Hecho |
| HU-08.3 | Como cliente quiero elegir seguro por viajero | 2 | ✅ Hecho |
| HU-08.4 | Como operador quiero ver los seguros de cada reserva | 1 | ✅ Hecho |
### Sprint 4 - Capacitaciones y reportes

**Objetivo:** Capacitaciones con asistencia y reportes PDF/Excel (el chatbot se retiró del alcance).

| Historia | Descripción | Pts | Estado |
|---|---|---|---|
| HU-09.1 | Como admin quiero registrar capacitaciones | 2 | ✅ Hecho |
| HU-09.2 | Como admin quiero registrar participantes | 2 | ✅ Hecho |
| HU-09.3 | Como admin quiero gestionar la asistencia | 2 | ✅ Hecho |
| HU-09.4 | Como operador/cliente quiero inscribirme y ver mi historial | 2 | ✅ Hecho |
| HU-10.1 | Como admin quiero un dashboard con KPIs | 3 | ✅ Hecho |
| HU-10.2 | Como admin quiero el reporte de reservas | 2 | ✅ Hecho |
| HU-10.3 | Como admin quiero consultar ingresos | 2 | ✅ Hecho |
| HU-10.4 | Como admin quiero los paquetes más vendidos | 2 | ✅ Hecho |
| HU-10.5 | Como admin quiero el reporte de clientes | 2 | ✅ Hecho |
| HU-10.6 | Como admin quiero estadísticas de actividades | 2 | ✅ Hecho |
| HU-10.7 | Como admin quiero exportar a PDF y Excel | 5 | ✅ Hecho |
| HU-10.8 | Como operador quiero los reportes de mis paquetes | 2 | ✅ Hecho |
| HU-11.1 | Como admin quiero administrar preguntas frecuentes | 2 | ⛔ Descartado |
| HU-11.2 | Como visitante quiero preguntar al chatbot | 3 | ⛔ Descartado |
| HU-11.3 | Como visitante quiero información de destinos, paquetes y precios | 5 | ⛔ Descartado |
| HU-11.4 | Como visitante quiero contactar por WhatsApp | 1 | ⛔ Descartado |
| HU-11.5 | Como visitante quiero respuestas rápidas | 1 | ⛔ Descartado |
| HU-11.6 | Como admin quiero lenguaje natural con un LLM | 5 | ⛔ Descartado |
### Sprint 5 - Turismo de naturaleza e interfaz

**Objetivo:** Módulo Madrevieja Videles, formularios FRM-POR-MV-02 y FT-TN-MV-01, y experiencia de usuario.

| Historia | Descripción | Pts | Estado |
|---|---|---|---|
| HU-12.1 | Página de inicio pública | 5 | ✅ Hecho |
| HU-12.2 | Layout de panel con menú según rol | 3 | ✅ Hecho |
| HU-12.3 | Componentes reutilizables | 5 | ✅ Hecho |
| HU-12.4 | Panel del cliente | 2 | ✅ Hecho |
| HU-12.5 | Panel del operador | 3 | ✅ Hecho |
| HU-12.6 | Panel del administrador | 3 | ✅ Hecho |
| HU-12.7 | Responsive y accesibilidad básica | 2 | ✅ Hecho |
| HU-14.1 | Como equipo quiero la base de datos del modelo v2 en Supabase | 5 | ✅ Hecho |
| HU-14.2 | Como admin quiero administrar los catálogos y la división territorial | 3 | ✅ Hecho |
| HU-14.3 | Como operador quiero registrar prestadores turísticos | 3 | ✅ Hecho |
| HU-14.4 | Como operador quiero diligenciar la ficha técnica del recorrido | 8 | ✅ Hecho |
| HU-14.5 | Como operador quiero publicar un recorrido solo cuando esté completo | 3 | ✅ Hecho |
| HU-14.6 | Como visitante quiero conocer y cotizar recorridos | 5 | ✅ Hecho |
| HU-14.7 | Como operador quiero validar los instrumentos diligenciados | 2 | ✅ Hecho |
| HU-14.8 | Como equipo quiero los mismos permisos en la API y en Supabase | 2 | ✅ Hecho |
| HU-14.9 | Como equipo quiero pruebas del módulo | 3 | ✅ Hecho |
| HU-14.10 | Como PST quiero diligenciar en la web el **Formulario de Portafolio FRM-POR-MV-02** igual al de Word | 5 | ✅ Hecho |
| HU-14.11 | Como PST quiero diligenciar en la web la **Ficha Técnica FT-TN-MV-01** igual a la de Word | 5 | ✅ Hecho |
| HU-14.12 | Como equipo quiero el proyecto enfocado en el **Valle del Cauca** | 4 | ✅ Hecho |
### Sprint 6 - DevOps y despliegue

**Objetivo:** Docker Compose, linters, CI/CD con GitHub Actions, GHCR, producción en Render y gestión Scrum.

| Historia | Descripción | Pts | Estado |
|---|---|---|---|
| HU-15.1 | Como desarrollador quiero levantar todo el entorno con Docker Compose | 5 | 🟡 En progreso |
| HU-15.2 | Como equipo quiero validar el código con linters | 3 | ✅ Hecho |
| HU-15.3 | Como equipo quiero pruebas automáticas con reportes | 3 | ✅ Hecho |
| HU-15.4 | Como equipo quiero un pipeline CI/CD | 5 | 🟡 En progreso |
| HU-15.5 | Como equipo quiero publicar las imágenes en GHCR | 3 | ⏳ Pendiente |
| HU-15.6 | Como evaluador quiero el entorno de producción en Render | 5 | ⏳ Pendiente |
| HU-15.7 | Como Scrum Master quiero gestionar el proyecto en GitHub Projects | 3 | 🟡 En progreso |
| HU-15.8 | Como Product Owner quiero la documentación Scrum | 3 | ✅ Hecho |
