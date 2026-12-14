# API del módulo de turismo de naturaleza – Madrevieja Videles

App `backend/apps/turismo`, montada en **`/api/v1/turismo/`** del mismo backend Django de SIGOT. Trabaja sobre el modelo de base de datos v2 (esquema `turismo` de Supabase, 58 tablas y 2 vistas), creado con `backend/scripts/supabase_turismo_madrevieja.sql`. Diagrama ER: [`diagrama_er_turismo.png`](diagrama_er_turismo.png).

## Cómo está construida

| Pieza | Archivo |
|---|---|
| 58 modelos + 2 vistas (`managed = False`: Django usa las tablas de Supabase, no las crea) | `apps/turismo/models/` (catalogos, prestadores, recorridos, riesgo, vistas) |
| Permisos, visibilidad y vistas genéricas (relaciones de llave compuesta y fichas 1:1) | `apps/turismo/api/base.py` |
| Endpoints por área | `apps/turismo/api/` (catalogos, prestadores, recorridos, instrumentos, generales, urls) |
| Reglas de negocio: cotizar, publicar, validar | `apps/turismo/servicios.py` |
| Errores de PostgreSQL (CHECK, UNIQUE, FK, triggers) traducidos a mensajes por campo | `apps/turismo/api/errores.py` |
| Comando que crea el esquema en local | `python manage.py cargar_esquema --si-falta` |
| Pruebas (32) | `backend/tests/turismo/` |

## Permisos (iguales a las políticas RLS del script de Supabase)

| Rol de SIGOT (permiso) | Puede |
|---|---|
| Visitante o cliente | Leer catálogos, territorio, entidades de emergencia, prestadores activos y recorridos **publicados** con sus secciones públicas; cotizar |
| Operador turístico y administrador (`turismo.gestionar`) | Leer y escribir todo, incluidas las secciones privadas (personas, respaldos, riesgos, requisitos legales, alistamiento, instrumentos y diligenciamientos) |
| Administrador (`turismo.catalogos`) | Además, editar catálogos, división territorial e instrumentos |

Los permisos se pueden reasignar a otros roles desde **Panel → Roles y permisos**.

## Endpoints principales (`/api/v1/turismo/...`)

| Recurso | Rutas |
|---|---|
| Catálogos (24) | `catalogos/<nombre>/` (ej. `catalogos/niveles-dificultad/`) |
| Territorio | `departamentos/`, `municipios/`, `corregimientos/`, `veredas/` |
| Personas y prestadores | `personas/`, `prestadores/`, `canales-contacto/` |
| Del prestador | `prestadores/<id>/respaldos/`, `.../ofertas-complementarias/`, `.../banco-fotografico/` |
| Recorridos | `recorridos/`, `portafolio/` |
| Fichas 1:1 | `recorridos/<id>/ubicacion/`, `.../caracterizacion/`, `.../condicion-comercial/` |
| Partes | `estaciones/`, `tarifas/`, `momentos-destacados/`, `articulaciones-potenciales/` (filtrar con `?recorrido=<id>`) |
| Relaciones N:M | `recorridos/<id>/aliados/`, `ejes-tematicos/`, `accesos-viales/`, `temporadas/`, `publicos-objetivo/`, `servicios-incluidos/`, `talento-humano/`, `equipamiento/`, `sostenibilidad/`, `entidades-emergencia/`, `riesgos/`, `requisitos-legales/`, `alistamiento/` |
| Acciones | `recorridos/<id>/ficha/`, `recorridos/<id>/cotizar/?visitantes=6`, `recorridos/<id>/cambiar-estado/`, `recorridos/<id>/avance/`, `diligenciamientos/<id>/validar/` |
| Otros | `entidades-emergencia/`, `instrumentos/`, `diligenciamientos/`, `resumen/` |
| Formularios oficiales (solo gestores) | `formularios/opciones/` (todos los catálogos y listas en una consulta) · `formularios/portafolio/` GET `?recorrido=` o `?prestador=` / POST · `formularios/ficha-tecnica/` GET `?recorrido=` / POST |

## Errores

Mismo formato que el resto de SIGOT: `{"detail": "...", "errores": {"campo": ["mensaje"]}}`. Ejemplo al crear un cuarto momento destacado:
`{"detail": "Numero orden: Debe estar entre 1 y 3 (máximo tres momentos).", "errores": {"numero_orden": ["Debe estar entre 1 y 3 (máximo tres momentos)."]}}`

## Pantallas del frontend que usan esta API

| Pantalla | Ruta | Endpoints |
|---|---|---|
| Portafolio público | `/turismo` | `portafolio/?search=&ordering=` |
| Ficha pública y cotizador | `/turismo/:id` | `recorridos/<id>/ficha/`, `recorridos/<id>/cotizar/`, `canales-contacto/?prestador=` |
| Inicio del módulo (indicadores) | `/panel/turismo` | `resumen/` |
| CRUD genérico (prestadores, personas, canales, recorridos, estaciones, tarifas, momentos, articulaciones, entidades, instrumentos, diligenciamientos, territorio, 24 catálogos) | `/panel/gestion/turismo-*` | Configuración en `frontend/src/pages/panel/turismo/config.js` |
| Ficha técnica del recorrido (pestañas) | `/panel/turismo/recorridos/:id` | `ficha/`, `avance/`, `cambiar-estado/`, fichas 1:1 (PUT) y relaciones N:M |
| Ficha del prestador | `/panel/turismo/prestadores/:id` | `prestadores/<id>/`, `respaldos/`, `ofertas-complementarias/`, `banco-fotografico/` |
| Validar diligenciamiento | `/panel/turismo/diligenciamientos/:id/validar` | `diligenciamientos/<id>/validar/` |
| Formularios oficiales (índice) | `/panel/turismo/formularios` | `diligenciamientos/` |
| Formulario de portafolio FRM-POR-MV-02 | `/panel/turismo/formularios/portafolio?recorrido=` | `formularios/opciones/`, `formularios/portafolio/` |
| Ficha técnica FT-TN-MV-01 | `/panel/turismo/formularios/ficha-tecnica?recorrido=` | `formularios/opciones/`, `formularios/ficha-tecnica/` |

Detalles útiles para el frontend:
- Cada relación devuelve `id` (el id del elemento, que se usa en la URL), `nombre` y `<campo>_nombre` para sus llaves foráneas (ej. `nivel_nombre`).
- Las partes y fichas devuelven `tipo_nombre`, `recorrido_nombre` y `nivel_dificultad_nombre`.
- El `estado` del recorrido es de solo lectura en el CRUD: se cambia con `cambiar-estado/`. Un diligenciamiento solo pasa a VALIDADO con `validar/`.

## Formularios oficiales (formato Word en la web)

Los dos instrumentos del proyecto se diligencian con el mismo orden y texto de los documentos Word y se guardan
**en una sola transacción** (si algo falla, no se guarda nada). La lógica está en `backend/apps/turismo/formularios.py`
y la validación en `backend/apps/turismo/api/formularios.py`.

| Instrumento | Dónde se guarda cada parte |
|---|---|
| **FRM-POR-MV-02** Portafolio (bloques A–D, preguntas 1–20) | A: `prestador_turistico`, `persona` (representante), `prestador_respaldo`, `canal_contacto` y ubicación · B: `recorrido`, `recorrido_prestador_aliado`, `momento_destacado`, `recorrido_caracterizacion`, `recorrido_ubicacion`, `recorrido_servicio_incluido`, `recorrido_condicion_comercial`, `tarifa` (por persona y grupo especial) · C: `oferta_complementaria`, `articulacion_potencial` · D: logo, colores y autorización en el prestador, `banco_fotografico` y `diligenciamiento` (declaración y firma) |
| **FT-TN-MV-01** Ficha técnica (secciones 1–6) | 1: `recorrido`, `recorrido_eje_tematico`, aliados con rol, `recorrido_ubicacion`, `recorrido_tipo_acceso_vial` · 2: `recorrido_caracterizacion`, `recorrido_temporada`, `recorrido_publico_objetivo` · 3: relato central y `estacion` · 4: `recorrido_perfil_talento`, `recorrido_equipamiento`, indumentaria, servicios incluidos · 5: `recorrido_riesgo`, `recorrido_requisito_legal`, `entidad_emergencia` + `recorrido_entidad_emergencia`, `recorrido_sostenibilidad` · 6: `tarifa` (por grupo y neta), `recorrido_condicion_comercial`, `recorrido_alistamiento` y `diligenciamiento` |

Reglas principales: al menos un canal (WhatsApp, teléfono o correo); experiencia conjunta con al menos un aliado distinto
del líder; mínimo ≤ máximo de personas; hora final posterior a la inicial; rangos de tarifas sin cruces; estaciones con
número único y dentro de la duración total; «Otro» siempre especificado; fotos solo con autorización de imagen; la
declaración exige el nombre de quien firma. Guardar de nuevo actualiza lo mismo (no duplica) y el diligenciamiento
abierto del instrumento; uno ya **validado** no se modifica y se crea uno nuevo.
