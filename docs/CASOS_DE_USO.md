# Casos de uso de SIGOT

**Actores**
- **Visitante:** persona sin sesión.
- **Cliente:** viajero registrado.
- **Operador:** operador turístico aprobado.
- **Administrador**.
- **Pasarela de pagos (Wompi)** y **servicio de correo (Brevo)**: sistemas externos.

```mermaid
flowchart LR
  V([Visitante]) --- CU01 & CU02 & CU03 & CU04 & CU06
  C([Cliente]) --- CU07 & CU08 & CU09 & CU10 & CU11
  O([Operador]) --- CU12 & CU13 & CU14 & CU15 & CU16 & CU17a & CU17 & CU18
  A([Administrador]) --- CU19 & CU20 & CU21 & CU22 & CU23 & CU24
  W([Wompi]) --- CU09
  CU01[Consultar destinos y paquetes]
  CU02[Ver ofertas vigentes]
  CU03[Consultar recorridos de naturaleza]
  CU04[Cotizar un recorrido]
  CU06[Registrarse]
  CU07[Reservar un paquete con viajeros]
  CU08[Agregar seguros de viaje]
  CU09[Pagar en línea]
  CU10[Ver historial de reservas]
  CU11[Inscribirse en capacitaciones]
  CU12[Gestionar paquetes y salidas]
  CU13[Gestionar hoteles y actividades]
  CU14[Gestionar ofertas e itinerarios]
  CU15[Gestionar reservas y cotizaciones]
  CU16[Gestionar prestadores y recorridos]
  CU17a[Diligenciar formularios oficiales FRM-POR-MV-02 y FT-TN-MV-01]
  CU17[Diligenciar la ficha técnica y publicar]
  CU18[Consultar reportes de su empresa]
  CU19[Aprobar operadores y gestionar usuarios]
  CU20[Configurar roles y permisos]
  CU21[Gestionar destinos, categorías y seguros]
  CU22[Gestionar capacitaciones y asistencia]
  CU23[Administrar catálogos de turismo]
  CU24[Reportes globales PDF y Excel]
```

## Especificación de los casos principales

| ID | Caso de uso | Actor | Flujo principal | Reglas y validaciones | Pantalla · API |
|---|---|---|---|---|---|
| CU-01 | Consultar destinos y paquetes | Visitante | 1. Busca o filtra. 2. Abre el detalle con galería, mapa, itinerario y salidas. | Solo se muestran los publicados de operadores aprobados. | `/destinos`, `/paquetes` · `/api/v1/paquetes/` |
| CU-03 | Consultar recorridos de naturaleza | Visitante | 1. Abre «Naturaleza». 2. Busca y ordena. 3. Ve la ficha: guion, momentos, servicios y condiciones. | Solo los recorridos PUBLICADOS. Las secciones privadas (riesgos, requisitos legales, alistamiento) no se muestran. | `/turismo`, `/turismo/:id` · `/api/v1/turismo/portafolio/`, `.../recorridos/<id>/ficha/` |
| CU-04 | Cotizar un recorrido | Visitante | 1. Indica el número de visitantes. 2. Recibe el valor por persona, el total y el anticipo. | El grupo debe estar entre el mínimo y el máximo. Se usa la tarifa vigente del rango: si varias aplican, la más baja. | `.../recorridos/<id>/cotizar/?visitantes=` |
| CU-06 | Registrarse | Visitante | 1. Llena el formulario como cliente u operador. 2. Inicia sesión. | Correo único y contraseña segura. El operador queda pendiente de aprobación. | `/registro` · `/api/v1/auth/registro/` |
| CU-07 | Reservar un paquete | Cliente | 1. Elige la salida. 2. Registra los viajeros. 3. Confirma. | Debe haber cupos disponibles. Los datos de cada viajero se validan. El cupo se descuenta de forma atómica. | `/reservar/:salidaId` · `/api/v1/reservas/` |
| CU-09 | Pagar en línea | Cliente, Wompi | 1. Paga en Wompi (sandbox). 2. Wompi notifica por webhook. 3. La reserva pasa a PAGADA. | Se verifica la firma de integridad del evento y el monto. | `/pagos/resultado` · `/api/v1/pagos/` |
| CU-12 | Gestionar paquetes y salidas | Operador | 1. Crea el paquete con destinos, hoteles y seguros. 2. Crea salidas con cupos. 3. Publica. | Solo edita lo suyo. Las noches no pueden superar los días. Las salidas deben tener fecha futura. | `/panel/gestion/paquetes` |
| CU-15 | Gestionar reservas y cotizaciones | Operador | 1. Cambia el estado de la reserva (queda en el historial). 2. Registra una cotización y la envía. 3. La convierte en reserva. | Las transiciones de estado son válidas y se respetan los cupos. | `/panel/reservas`, `/panel/gestion/cotizaciones` |
| CU-16 | Gestionar prestadores y recorridos | Operador | 1. Registra la persona representante. 2. Crea el prestador y sus canales. 3. Crea el recorrido (nace en BORRADOR). | El corregimiento y la vereda deben pertenecer al municipio. El nombre del recorrido es único por prestador. | `/panel/turismo` |
| CU-17 | Diligenciar ficha técnica y publicar | Operador | 1. Completa la ubicación, la caracterización y la condición comercial. 2. Agrega estaciones y tarifas. 3. Registra riesgos, requisitos y alistamiento. 4. Pulsa «Publicar». | Para publicar se exigen las 3 fichas, ≥1 tarifa y ≥1 estación. Máximo 3 momentos destacados. La BD valida los CHECK y los rangos. | `/panel/turismo/recorridos/:id` · `.../cambiar-estado/` |
| CU-17a | Diligenciar los formularios oficiales (FRM-POR-MV-02 y FT-TN-MV-01) | Operador (PST) | 1. Abre «Formularios oficiales». 2. Llena el portafolio (bloques A–D) y firma la declaración. 3. Continúa con la ficha técnica (secciones 1–6). 4. Guarda e imprime. | Mismas preguntas y casillas del Word. Todo se guarda en una transacción. Sin declaración queda en borrador. Rangos de tarifas sin cruces, estaciones dentro de la duración, aliados distintos del líder. | `/panel/turismo/formularios` · `/api/v1/turismo/formularios/` |
| CU-17b | Validar un diligenciamiento | Operador | 1. Abre «Validar». 2. Elige quién valida. | La declaración de veracidad debe estar aceptada y quien valida debe ser distinto de quien elaboró. | `/panel/turismo/diligenciamientos/:id/validar` |
| CU-19 | Aprobar operadores | Administrador | 1. Revisa la empresa. 2. Aprueba o revoca. | Al aprobar se envía un correo (Brevo). | `/panel/gestion/operadores` |
| CU-20 | Configurar roles y permisos | Administrador | 1. Marca o desmarca permisos por rol. 2. Guarda. | El rol Administrador conserva todos los permisos. | `/panel/roles` · `/api/v1/roles/` |
| CU-23 | Administrar catálogos de turismo | Administrador | 1. Elige uno de los 24 catálogos o la división territorial. 2. Crea, edita o desactiva registros. | El código va en MAYÚSCULAS y es único. No se borra un registro en uso (la BD responde 409). | `/panel/turismo` |
| CU-24 | Reportes | Administrador, Operador | 1. Filtra por fechas. 2. Ve las gráficas. 3. Exporta a PDF o Excel. | El operador solo ve los datos de su empresa. | `/panel/reportes` |

El CU-05 (usar el chatbot) se retiró por decisión del Product Owner. Los demás casos (CU-02, 08, 10, 11, 13, 14, 18, 21 y 22) siguen el mismo patrón: listar, crear, editar y eliminar con validación en el frontend y en la API. Su detalle está en el [backlog final](BACKLOG_FINAL_SIGOT.md).
