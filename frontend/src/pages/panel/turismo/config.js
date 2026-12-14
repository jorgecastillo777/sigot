/**
 * Configuración del módulo de turismo de naturaleza (Madrevieja Videles) en el panel.
 * Usa el mismo CRUD genérico de SIGOT (Gestion.jsx + FormularioRecurso.jsx): cada recurso define
 * su endpoint en /api/v1/turismo/, columnas y campos con validaciones.
 */
import { Building2, ClipboardCheck, FileSpreadsheet, Footprints, ListChecks, Map, Phone, Siren, Sparkles, Tags, UserRound, Wallet } from "lucide-react";

const T = "/turismo";
const GESTIONAR = "turismo.gestionar";
const CATALOGOS = "turismo.catalogos";
const SI_NO = { tipo: "booleano" };
const TODOS = { page_size: 200 };

const catalogo = (ruta) => ({ endpoint: `${T}/catalogos/${ruta}/` });
const prestadores = { endpoint: `${T}/prestadores/`, params: TODOS, texto: "nombre_comercial" };
const personas = { endpoint: `${T}/personas/`, params: TODOS, texto: "nombre_completo" };
const recorridos = { endpoint: `${T}/recorridos/`, params: TODOS, texto: "nombre_comercial" };

// ---------- 24 catálogos (solo administrador) ----------
export const CATALOGOS_TURISMO = [
  ["tipos-canal-contacto", "Tipos de canal de contacto"],
  ["tipos-respaldo", "Tipos de respaldo legal"],
  ["servicios-complementarios", "Servicios complementarios"],
  ["tipos-foto", "Tipos de foto"],
  ["estados-diligenciamiento", "Estados de diligenciamiento"],
  ["modalidades-recorrido", "Modalidades de recorrido"],
  ["estados-recorrido", "Estados de recorrido"],
  ["ejes-tematicos", "Ejes temáticos"],
  ["tipos-acceso-vial", "Tipos de acceso vial"],
  ["niveles-dificultad", "Niveles de dificultad"],
  ["temporadas", "Temporadas"],
  ["publicos-objetivo", "Públicos objetivo"],
  ["servicios-incluidos", "Servicios incluidos"],
  ["perfiles-talento-humano", "Perfiles de talento humano"],
  ["equipamientos", "Equipamiento"],
  ["tipos-estacion", "Tipos de estación"],
  ["categorias-riesgo", "Categorías de riesgo"],
  ["niveles-riesgo", "Niveles de riesgo"],
  ["riesgos", "Riesgos"],
  ["requisitos-legales", "Requisitos legales"],
  ["criterios-sostenibilidad", "Criterios de sostenibilidad"],
  ["items-alistamiento", "Ítems de alistamiento"],
  ["tipos-tarifa", "Tipos de tarifa"],
  ["tipos-entidad-emergencia", "Tipos de entidad de emergencia"],
];

const CODIGO = { nombre: "codigo", etiqueta: "Código", requerido: true, max: 40, patron: [/^[A-Z0-9_]+$/, "Use MAYÚSCULAS, números y guion bajo."], ayuda: "Ej: AVITURISMO" };
const ACTIVO = { nombre: "esta_activo", etiqueta: "Activo", tipo: "checkbox", inicial: true };

function recursoCatalogo([ruta, titulo]) {
  const esRiesgo = ruta === "riesgos";
  return {
    clave: `turismo-cat-${ruta}`, titulo, singular: "registro", endpoint: `${T}/catalogos/${ruta}/`, permiso: CATALOGOS,
    icono: Tags, oculto: true, sinPaginacion: true,
    columnas: [
      { campo: "codigo", titulo: "Código" },
      { campo: "nombre", titulo: "Nombre" },
      ...(esRiesgo ? [{ campo: "categoria_nombre", titulo: "Categoría" }] : []),
      { campo: "esta_activo", titulo: "Activo", ...SI_NO },
    ],
    campos: esRiesgo
      ? [
          { nombre: "categoria", etiqueta: "Categoría de riesgo", tipo: "select", requerido: true, opciones: catalogo("categorias-riesgo") },
          CODIGO,
          { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 150 },
          { nombre: "medida_preventiva_sugerida", etiqueta: "Medida preventiva sugerida", tipo: "textarea", ancho: "completo" },
          { nombre: "protocolo_reaccion_sugerido", etiqueta: "Protocolo de reacción sugerido", tipo: "textarea", ancho: "completo" },
          ACTIVO,
        ]
      : [
          CODIGO,
          { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 150 },
          { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", max: 300, ancho: "completo" },
          ACTIVO,
        ],
  };
}

// ---------- Recursos con id propio (CRUD genérico) ----------
const RECURSOS_BASE = {
  "turismo-prestadores": {
    clave: "turismo-prestadores", titulo: "Prestadores turísticos (PST)", singular: "prestador", endpoint: `${T}/prestadores/`, permiso: GESTIONAR, icono: Building2, oculto: true,
    columnas: [
      { campo: "nombre_comercial", titulo: "Prestador" },
      { campo: "numero_registro", titulo: "RNT" },
      { campo: "municipio_nombre", titulo: "Municipio" },
      { campo: "esta_activo", titulo: "Activo", ...SI_NO },
    ],
    campos: [
      { nombre: "nombre_comercial", etiqueta: "Nombre comercial", requerido: true, max: 150 },
      { nombre: "numero_registro", etiqueta: "Registro Nacional de Turismo (RNT)", max: 30 },
      { nombre: "representante", etiqueta: "Representante legal", tipo: "select", requerido: true, opciones: personas, ayuda: "Si no aparece, créelo en «Personas»." },
      { nombre: "cargo_representante", etiqueta: "Cargo del representante", max: 100 },
      { nombre: "municipio", etiqueta: "Municipio", tipo: "select", requerido: true, opciones: { endpoint: `${T}/municipios/` } },
      { nombre: "corregimiento", etiqueta: "Corregimiento", tipo: "select", opcional: true, opciones: { endpoint: `${T}/corregimientos/` } },
      { nombre: "vereda", etiqueta: "Vereda", tipo: "select", opcional: true, opciones: { endpoint: `${T}/veredas/` } },
      { nombre: "historia_emprendimiento", etiqueta: "Historia del emprendimiento", tipo: "textarea", max: 600, ancho: "completo" },
      { nombre: "propuesta_valor", etiqueta: "Propuesta de valor", tipo: "textarea", ancho: "completo" },
      { nombre: "colores_marca", etiqueta: "Colores de marca", max: 200 },
      { nombre: "tiene_logo_alta_resolucion", etiqueta: "Tiene logo en alta resolución", tipo: "checkbox" },
      { nombre: "autoriza_uso_imagen", etiqueta: "Autoriza el uso de su imagen", tipo: "checkbox" },
      { nombre: "esta_activo", etiqueta: "Activo (visible al público)", tipo: "checkbox", inicial: true },
    ],
    acciones: [
      { texto: "Ficha", ruta: (f) => `/panel/turismo/prestadores/${f.id}` },
      { texto: "Canales", ruta: (f) => `/panel/gestion/turismo-canales?prestador=${f.id}` },
    ],
  },
  "turismo-canales": {
    clave: "turismo-canales", titulo: "Canales de contacto", singular: "canal", endpoint: `${T}/canales-contacto/`, permiso: GESTIONAR, icono: Phone, oculto: true, filtroDesdeUrl: ["prestador"],
    columnas: [
      { campo: "prestador_nombre", titulo: "Prestador" },
      { campo: "tipo_nombre", titulo: "Tipo" },
      { campo: "valor", titulo: "Valor" },
      { campo: "es_principal", titulo: "Principal", ...SI_NO },
    ],
    campos: [
      { nombre: "prestador", etiqueta: "Prestador", tipo: "select", requerido: true, opciones: prestadores },
      { nombre: "tipo", etiqueta: "Tipo de canal", tipo: "select", requerido: true, opciones: catalogo("tipos-canal-contacto") },
      { nombre: "valor", etiqueta: "Número, correo o usuario", requerido: true, max: 200 },
      { nombre: "es_principal", etiqueta: "Es el canal principal de este tipo", tipo: "checkbox" },
    ],
  },
  "turismo-personas": {
    clave: "turismo-personas", titulo: "Personas", singular: "persona", femenino: true, endpoint: `${T}/personas/`, permiso: GESTIONAR, icono: UserRound, oculto: true,
    columnas: [{ campo: "nombre_completo", titulo: "Nombre" }, { campo: "numero_documento", titulo: "Documento" }],
    campos: [
      { nombre: "nombre_completo", etiqueta: "Nombre completo", requerido: true, min: 3, max: 150 },
      { nombre: "numero_documento", etiqueta: "Número de documento", max: 20, patron: [/^[A-Za-z0-9-]{4,20}$/, "Documento inválido (4 a 20 letras, números o guiones)."] },
    ],
  },
  "turismo-recorridos": {
    clave: "turismo-recorridos", titulo: "Recorridos", singular: "recorrido", endpoint: `${T}/recorridos/`, permiso: GESTIONAR, icono: Footprints, oculto: true,
    columnas: [
      { campo: "nombre_comercial", titulo: "Recorrido" },
      { campo: "prestador_lider_nombre", titulo: "Prestador líder" },
      { campo: "modalidad_nombre", titulo: "Modalidad" },
      { campo: "estado_codigo", titulo: "Estado", tipo: "estado" },
    ],
    campos: [
      { nombre: "nombre_comercial", etiqueta: "Nombre comercial", requerido: true, max: 150 },
      { nombre: "eslogan", etiqueta: "Eslogan", max: 250 },
      { nombre: "prestador_lider", etiqueta: "Prestador líder", tipo: "select", requerido: true, opciones: prestadores },
      { nombre: "modalidad", etiqueta: "Modalidad", tipo: "select", requerido: true, opciones: catalogo("modalidades-recorrido") },
      { nombre: "descripcion_experiencia", etiqueta: "Descripción de la experiencia", tipo: "textarea", ancho: "completo" },
      { nombre: "relato_central", etiqueta: "Relato central", tipo: "textarea", ancho: "completo" },
    ],
    acciones: [{ texto: "Ficha técnica", ruta: (f) => `/panel/turismo/recorridos/${f.id}` }],
  },
  "turismo-estaciones": {
    clave: "turismo-estaciones", titulo: "Estaciones del guion", singular: "estación", femenino: true, endpoint: `${T}/estaciones/`, permiso: GESTIONAR, icono: Map, oculto: true, filtroDesdeUrl: ["recorrido"],
    columnas: [
      { campo: "recorrido_nombre", titulo: "Recorrido" },
      { campo: "numero_orden", titulo: "Orden" },
      { campo: "nombre", titulo: "Estación" },
      { campo: "tipo_nombre", titulo: "Tipo" },
      { campo: "minuto_inicio", titulo: "Min. inicio" },
      { campo: "minuto_fin", titulo: "Min. fin" },
    ],
    campos: [
      { nombre: "recorrido", etiqueta: "Recorrido", tipo: "select", requerido: true, opciones: recorridos },
      { nombre: "tipo", etiqueta: "Tipo de estación", tipo: "select", requerido: true, opciones: catalogo("tipos-estacion") },
      { nombre: "numero_orden", etiqueta: "Orden (0 = bienvenida)", tipo: "number", requerido: true, min: 0, max: 50 },
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 150 },
      { nombre: "minuto_inicio", etiqueta: "Minuto de inicio", tipo: "number", min: 0, max: 1440 },
      { nombre: "minuto_fin", etiqueta: "Minuto de fin", tipo: "number", min: 0, max: 1440, validar: (v, t) => (v !== "" && t.minuto_inicio !== "" && Number(v) < Number(t.minuto_inicio) ? "Debe ser mayor o igual al minuto de inicio." : null) },
      { nombre: "sector_lugar", etiqueta: "Sector o lugar", max: 150 },
      { nombre: "recurso_focal", etiqueta: "Recurso focal", max: 300 },
      { nombre: "tema_guion", etiqueta: "Tema del guion", tipo: "textarea", ancho: "completo" },
      { nombre: "tecnica_interpretativa", etiqueta: "Técnica interpretativa", tipo: "textarea" },
      { nombre: "apoyo_didactico", etiqueta: "Apoyo didáctico", max: 250 },
      { nombre: "prestador_responsable", etiqueta: "Prestador responsable", tipo: "select", opcional: true, opciones: prestadores },
    ],
  },
  "turismo-tarifas": {
    clave: "turismo-tarifas", titulo: "Tarifas de recorridos", singular: "tarifa", femenino: true, endpoint: `${T}/tarifas/`, permiso: GESTIONAR, icono: Wallet, oculto: true, filtroDesdeUrl: ["recorrido"],
    columnas: [
      { campo: "recorrido_nombre", titulo: "Recorrido" },
      { campo: "tipo_nombre", titulo: "Tipo" },
      { campo: "visitantes_desde", titulo: "Desde" },
      { campo: "visitantes_hasta", titulo: "Hasta" },
      { campo: "valor_cop", titulo: "Valor", tipo: "dinero" },
      { campo: "fecha_vigencia_desde", titulo: "Vigente desde", tipo: "fecha" },
    ],
    campos: [
      { nombre: "recorrido", etiqueta: "Recorrido", tipo: "select", requerido: true, opciones: recorridos },
      { nombre: "tipo", etiqueta: "Tipo de tarifa", tipo: "select", requerido: true, opciones: catalogo("tipos-tarifa") },
      { nombre: "visitantes_desde", etiqueta: "Visitantes desde", tipo: "number", requerido: true, min: 1, max: 500 },
      { nombre: "visitantes_hasta", etiqueta: "Visitantes hasta (vacío = sin tope)", tipo: "number", min: 1, max: 500, validar: (v, t) => (v !== "" && Number(v) < Number(t.visitantes_desde) ? "Debe ser mayor o igual a «desde»." : null) },
      { nombre: "valor_cop", etiqueta: "Valor por persona (COP)", tipo: "number", requerido: true, min: 0 },
      { nombre: "fecha_vigencia_desde", etiqueta: "Vigente desde", tipo: "date", requerido: true },
      { nombre: "fecha_vigencia_hasta", etiqueta: "Vigente hasta", tipo: "date", validar: (v, t) => (v && t.fecha_vigencia_desde && v < t.fecha_vigencia_desde ? "Debe ser igual o posterior al inicio." : null) },
    ],
  },
  "turismo-momentos": {
    clave: "turismo-momentos", titulo: "Momentos destacados", singular: "momento", endpoint: `${T}/momentos-destacados/`, permiso: GESTIONAR, icono: Sparkles, oculto: true, filtroDesdeUrl: ["recorrido"],
    columnas: [{ campo: "recorrido_nombre", titulo: "Recorrido" }, { campo: "numero_orden", titulo: "Orden" }, { campo: "descripcion", titulo: "Momento" }],
    campos: [
      { nombre: "recorrido", etiqueta: "Recorrido", tipo: "select", requerido: true, opciones: recorridos },
      { nombre: "numero_orden", etiqueta: "Orden (1 a 3)", tipo: "number", requerido: true, min: 1, max: 3 },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", requerido: true, max: 300, ancho: "completo" },
    ],
  },
  "turismo-articulaciones": {
    clave: "turismo-articulaciones", titulo: "Articulaciones potenciales", singular: "articulación", femenino: true, endpoint: `${T}/articulaciones-potenciales/`, permiso: GESTIONAR, icono: ListChecks, oculto: true, filtroDesdeUrl: ["recorrido"],
    columnas: [{ campo: "recorrido_nombre", titulo: "Recorrido" }, { campo: "prestador_nombre", titulo: "Prestador" }, { campo: "descripcion", titulo: "Descripción" }],
    campos: [
      { nombre: "recorrido", etiqueta: "Recorrido", tipo: "select", requerido: true, opciones: recorridos },
      { nombre: "prestador", etiqueta: "Prestador (opcional)", tipo: "select", opcional: true, opciones: prestadores },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", max: 300, ancho: "completo", validar: (v, t) => (!v && !t.prestador ? "Indique un prestador o una descripción." : null) },
    ],
  },
  "turismo-entidades": {
    clave: "turismo-entidades", titulo: "Entidades de emergencia", singular: "entidad", femenino: true, endpoint: `${T}/entidades-emergencia/`, permiso: GESTIONAR, icono: Siren, oculto: true,
    columnas: [{ campo: "nombre", titulo: "Entidad" }, { campo: "tipo_nombre", titulo: "Tipo" }, { campo: "telefono", titulo: "Teléfono" }],
    campos: [
      { nombre: "tipo", etiqueta: "Tipo", tipo: "select", requerido: true, opciones: catalogo("tipos-entidad-emergencia") },
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 150 },
      { nombre: "telefono", etiqueta: "Teléfono", max: 20, patron: [/^\+?\d{3,15}$/, "Solo números (3 a 15 dígitos)."] },
      { nombre: "municipio", etiqueta: "Municipio", tipo: "select", opcional: true, opciones: { endpoint: `${T}/municipios/` } },
    ],
  },
  "turismo-instrumentos": {
    clave: "turismo-instrumentos", titulo: "Instrumentos", singular: "instrumento", endpoint: `${T}/instrumentos/`, permiso: CATALOGOS, icono: FileSpreadsheet, oculto: true, sinPaginacion: true,
    columnas: [{ campo: "codigo", titulo: "Código" }, { campo: "nombre", titulo: "Nombre" }, { campo: "version", titulo: "Versión" }, { campo: "anio_vigencia", titulo: "Año" }],
    campos: [
      { nombre: "codigo", etiqueta: "Código", requerido: true, max: 30 },
      { nombre: "version", etiqueta: "Versión", requerido: true, max: 10 },
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 250, ancho: "completo" },
      { nombre: "anio_vigencia", etiqueta: "Año de vigencia", tipo: "number", requerido: true, min: 2000, max: 2100 },
    ],
  },
  "turismo-diligenciamientos": {
    clave: "turismo-diligenciamientos", titulo: "Diligenciamientos", singular: "diligenciamiento", endpoint: `${T}/diligenciamientos/`, permiso: GESTIONAR, icono: ClipboardCheck, oculto: true,
    columnas: [
      { campo: "instrumento_nombre", titulo: "Instrumento" },
      { campo: "prestador_nombre", titulo: "Prestador" },
      { campo: "recorrido_nombre", titulo: "Recorrido" },
      { campo: "fecha_diligenciamiento", titulo: "Fecha", tipo: "fecha" },
      { campo: "estado_codigo", titulo: "Estado", tipo: "estado", texto: "estado_nombre" },
    ],
    campos: [
      { nombre: "instrumento", etiqueta: "Instrumento", tipo: "select", requerido: true, opciones: { endpoint: `${T}/instrumentos/`, texto: (o) => `${o.codigo} v${o.version} · ${o.nombre}` } },
      { nombre: "prestador", etiqueta: "Prestador", tipo: "select", requerido: true, opciones: prestadores },
      { nombre: "recorrido", etiqueta: "Recorrido (solo ficha técnica)", tipo: "select", opcional: true, opciones: recorridos },
      { nombre: "estado", etiqueta: "Estado", tipo: "select", requerido: true, opciones: { ...catalogo("estados-diligenciamiento"), filtrar: (o) => o.codigo !== "VALIDADO" } },
      { nombre: "fecha_diligenciamiento", etiqueta: "Fecha de diligenciamiento", tipo: "date", requerido: true },
      { nombre: "persona_elabora", etiqueta: "Persona que elabora", tipo: "select", requerido: true, opciones: personas },
      { nombre: "acepta_declaracion_veracidad", etiqueta: "Acepta la declaración de veracidad", tipo: "checkbox" },
      { nombre: "persona_firmante", etiqueta: "Persona firmante", tipo: "select", opcional: true, opciones: personas, validar: (v, t) => (t.acepta_declaracion_veracidad && !v ? "Obligatorio si acepta la declaración." : null) },
      { nombre: "fecha_declaracion", etiqueta: "Fecha de la declaración", tipo: "date", validar: (v, t) => (t.acepta_declaracion_veracidad && !v ? "Obligatoria si acepta la declaración." : null) },
    ],
    acciones: [{ texto: "Validar", ruta: (f) => `/panel/turismo/diligenciamientos/${f.id}/validar`, visible: (f) => f.estado_codigo !== "VALIDADO" }],
  },
  "turismo-departamentos": {
    clave: "turismo-departamentos", titulo: "Departamentos", singular: "departamento", endpoint: `${T}/departamentos/`, permiso: CATALOGOS, icono: Map, oculto: true, sinPaginacion: true,
    columnas: [{ campo: "codigo_dane", titulo: "Código DANE" }, { campo: "nombre", titulo: "Departamento" }],
    campos: [
      { nombre: "codigo_dane", etiqueta: "Código DANE (2 dígitos)", requerido: true, patron: [/^\d{2}$/, "Debe tener 2 dígitos."] },
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 80 },
    ],
  },
  "turismo-municipios": {
    clave: "turismo-municipios", titulo: "Municipios", singular: "municipio", endpoint: `${T}/municipios/`, permiso: CATALOGOS, icono: Map, oculto: true, sinPaginacion: true,
    columnas: [{ campo: "codigo_dane", titulo: "Código DANE" }, { campo: "nombre", titulo: "Municipio" }, { campo: "departamento_nombre", titulo: "Departamento" }],
    campos: [
      { nombre: "departamento", etiqueta: "Departamento", tipo: "select", requerido: true, opciones: { endpoint: `${T}/departamentos/` } },
      { nombre: "codigo_dane", etiqueta: "Código DANE (5 dígitos)", requerido: true, patron: [/^\d{5}$/, "Debe tener 5 dígitos."] },
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 80 },
    ],
  },
  "turismo-corregimientos": {
    clave: "turismo-corregimientos", titulo: "Corregimientos", singular: "corregimiento", endpoint: `${T}/corregimientos/`, permiso: CATALOGOS, icono: Map, oculto: true, sinPaginacion: true,
    columnas: [{ campo: "nombre", titulo: "Corregimiento" }, { campo: "municipio_nombre", titulo: "Municipio" }],
    campos: [
      { nombre: "municipio", etiqueta: "Municipio", tipo: "select", requerido: true, opciones: { endpoint: `${T}/municipios/` } },
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 80 },
    ],
  },
  "turismo-veredas": {
    clave: "turismo-veredas", titulo: "Veredas", singular: "vereda", femenino: true, endpoint: `${T}/veredas/`, permiso: CATALOGOS, icono: Map, oculto: true, sinPaginacion: true,
    columnas: [{ campo: "nombre", titulo: "Vereda" }, { campo: "municipio_nombre", titulo: "Municipio" }, { campo: "corregimiento_nombre", titulo: "Corregimiento" }],
    campos: [
      { nombre: "municipio", etiqueta: "Municipio", tipo: "select", requerido: true, opciones: { endpoint: `${T}/municipios/` } },
      { nombre: "corregimiento", etiqueta: "Corregimiento", tipo: "select", opcional: true, opciones: { endpoint: `${T}/corregimientos/` } },
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 80 },
    ],
  },
};

/** Recursos del módulo para el CRUD genérico (se suman a RECURSOS en recursos.js). */
export const RECURSOS_TURISMO = {
  ...RECURSOS_BASE,
  ...Object.fromEntries(CATALOGOS_TURISMO.map((c) => [`turismo-cat-${c[0]}`, recursoCatalogo(c)])),
};

/** Accesos del panel de turismo, agrupados (página TurismoInicio). */
export const GRUPOS_TURISMO = [
  { titulo: "Portafolio", claves: ["turismo-prestadores", "turismo-recorridos", "turismo-personas", "turismo-canales"] },
  { titulo: "Ficha técnica de recorridos", claves: ["turismo-estaciones", "turismo-tarifas", "turismo-momentos", "turismo-articulaciones"] },
  { titulo: "Seguridad e instrumentos", claves: ["turismo-entidades", "turismo-diligenciamientos", "turismo-instrumentos"] },
  { titulo: "División territorial", claves: ["turismo-departamentos", "turismo-municipios", "turismo-corregimientos", "turismo-veredas"] },
];

// ---------- Secciones de llave compuesta (editor de relaciones) ----------
const detalle = (max) => ({ nombre: "detalle", etiqueta: "Detalle", max, ancho: "completo" });
const cumplido = (inicial) => ({ nombre: "esta_cumplido", etiqueta: "Cumplido", tipo: "checkbox", inicial });

/** Relaciones N:M del recorrido: /turismo/recorridos/<id>/<ruta>/ */
export const RELACIONES_RECORRIDO = [
  { ruta: "aliados", titulo: "Prestadores aliados", elemento: "prestador", etiqueta: "Prestador aliado", opciones: prestadores, campos: [{ nombre: "rol_servicio", etiqueta: "Rol o servicio que aporta", max: 200, ancho: "completo" }] },
  { ruta: "ejes-tematicos", titulo: "Ejes temáticos", elemento: "eje_tematico", etiqueta: "Eje temático", opciones: catalogo("ejes-tematicos"), campos: [detalle(150)] },
  { ruta: "accesos-viales", titulo: "Accesos viales", elemento: "tipo_acceso_vial", etiqueta: "Tipo de acceso", opciones: catalogo("tipos-acceso-vial"), campos: [] },
  { ruta: "temporadas", titulo: "Temporadas", elemento: "temporada", etiqueta: "Temporada", opciones: catalogo("temporadas"), campos: [] },
  { ruta: "publicos-objetivo", titulo: "Públicos objetivo", elemento: "publico_objetivo", etiqueta: "Público objetivo", opciones: catalogo("publicos-objetivo"), campos: [] },
  { ruta: "servicios-incluidos", titulo: "Servicios incluidos", elemento: "servicio_incluido", etiqueta: "Servicio", opciones: catalogo("servicios-incluidos"), campos: [detalle(250)] },
  { ruta: "talento-humano", titulo: "Talento humano", elemento: "perfil", etiqueta: "Perfil", opciones: catalogo("perfiles-talento-humano"), campos: [{ nombre: "cantidad_personas", etiqueta: "Cantidad de personas", tipo: "number", requerido: true, min: 1, max: 100, inicial: 1 }] },
  { ruta: "equipamiento", titulo: "Equipamiento", elemento: "equipamiento", etiqueta: "Equipo", opciones: catalogo("equipamientos"), campos: [detalle(200)] },
  { ruta: "sostenibilidad", titulo: "Criterios de sostenibilidad", elemento: "criterio", etiqueta: "Criterio", opciones: catalogo("criterios-sostenibilidad"), campos: [cumplido(true), detalle(300)] },
  { ruta: "entidades-emergencia", titulo: "Entidades de emergencia", elemento: "entidad", etiqueta: "Entidad", opciones: { endpoint: `${T}/entidades-emergencia/`, params: TODOS }, campos: [{ nombre: "tiempo_traslado_minutos", etiqueta: "Tiempo de traslado (min)", tipo: "number", min: 0, max: 600 }] },
  { ruta: "riesgos", titulo: "Matriz de riesgos", elemento: "riesgo", etiqueta: "Riesgo", opciones: catalogo("riesgos"), campos: [
    { nombre: "nivel", etiqueta: "Nivel de riesgo", tipo: "select", requerido: true, opciones: catalogo("niveles-riesgo") },
    { nombre: "medidas_preventivas", etiqueta: "Medidas preventivas", tipo: "textarea", ancho: "completo" },
    { nombre: "protocolo_reaccion", etiqueta: "Protocolo de reacción", tipo: "textarea", ancho: "completo" },
  ] },
  { ruta: "requisitos-legales", titulo: "Requisitos legales", elemento: "requisito", etiqueta: "Requisito", opciones: catalogo("requisitos-legales"), campos: [cumplido(false)] },
  { ruta: "alistamiento", titulo: "Alistamiento", elemento: "item", etiqueta: "Ítem", opciones: catalogo("items-alistamiento"), campos: [cumplido(false), { nombre: "fecha_cumplimiento", etiqueta: "Fecha de cumplimiento", tipo: "date", validar: (v, t) => (t.esta_cumplido && !v ? "Indique la fecha en que se cumplió." : null) }] },
];

/** Relaciones del prestador: /turismo/prestadores/<id>/<ruta>/ */
export const RELACIONES_PRESTADOR = [
  { ruta: "respaldos", titulo: "Respaldos legales", elemento: "tipo", etiqueta: "Tipo de respaldo", opciones: catalogo("tipos-respaldo"), campos: [
    { nombre: "identificador", etiqueta: "Número o identificador", requerido: true, max: 150 },
    { nombre: "entidad_emisora", etiqueta: "Entidad emisora", max: 150 },
    { nombre: "fecha_vencimiento", etiqueta: "Fecha de vencimiento", tipo: "date" },
  ] },
  { ruta: "ofertas-complementarias", titulo: "Oferta complementaria", elemento: "servicio", etiqueta: "Servicio", opciones: catalogo("servicios-complementarios"), campos: [detalle(250)] },
  { ruta: "banco-fotografico", titulo: "Banco fotográfico", elemento: "tipo_foto", etiqueta: "Tipo de foto", opciones: catalogo("tipos-foto"), campos: [{ nombre: "cantidad_fotos", etiqueta: "Cantidad de fotos", tipo: "number", requerido: true, min: 0, max: 1000 }] },
];

/** Fichas 1:1 del recorrido: /turismo/recorridos/<id>/<ruta>/ (PUT crea o reemplaza). */
export const FICHAS_RECORRIDO = [
  { ruta: "ubicacion", titulo: "Ubicación", singular: "ubicación", campos: [
    { nombre: "ecosistema_sector", etiqueta: "Ecosistema o sector", requerido: true, max: 100, inicial: "Madrevieja Videles" },
    { nombre: "punto_encuentro", etiqueta: "Punto de encuentro", max: 250 },
    { nombre: "punto_inicio", etiqueta: "Punto de inicio", max: 200 },
    { nombre: "punto_finalizacion", etiqueta: "Punto de finalización", max: 200 },
    { nombre: "latitud_inicio", etiqueta: "Latitud de inicio", tipo: "number", min: -90, max: 90, paso: "any", ayuda: "Ej: 3.763" },
    { nombre: "longitud_inicio", etiqueta: "Longitud de inicio", tipo: "number", min: -180, max: 180, paso: "any", ayuda: "Ej: -76.333" },
  ] },
  { ruta: "caracterizacion", titulo: "Caracterización", singular: "caracterización", campos: [
    { nombre: "duracion_minutos", etiqueta: "Duración (minutos)", tipo: "number", min: 1, max: 1440 },
    { nombre: "distancia_km", etiqueta: "Distancia (km)", tipo: "number", min: 0, max: 999, paso: "0.01" },
    { nombre: "nivel_dificultad", etiqueta: "Nivel de dificultad", tipo: "select", opcional: true, opciones: catalogo("niveles-dificultad") },
    { nombre: "altitud_minima_msnm", etiqueta: "Altitud mínima (msnm)", tipo: "number", min: -500, max: 9000 },
    { nombre: "altitud_maxima_msnm", etiqueta: "Altitud máxima (msnm)", tipo: "number", min: -500, max: 9000, validar: (v, t) => (v !== "" && t.altitud_minima_msnm !== "" && Number(v) < Number(t.altitud_minima_msnm) ? "Debe ser mayor o igual a la mínima." : null) },
    { nombre: "desnivel_m", etiqueta: "Desnivel (m)", tipo: "number", min: 0, max: 9000 },
    { nombre: "cantidad_minima_visitantes", etiqueta: "Mínimo de visitantes", tipo: "number", min: 1, max: 500 },
    { nombre: "cantidad_maxima_visitantes", etiqueta: "Máximo de visitantes", tipo: "number", min: 1, max: 500, validar: (v, t) => (v !== "" && t.cantidad_minima_visitantes !== "" && Number(v) < Number(t.cantidad_minima_visitantes) ? "Debe ser mayor o igual al mínimo." : null) },
    { nombre: "visitantes_por_guia", etiqueta: "Visitantes por guía", tipo: "number", min: 1, max: 100 },
    { nombre: "edad_minima_anios", etiqueta: "Edad mínima (años)", tipo: "number", min: 0, max: 100 },
    { nombre: "hora_inicio_recomendada", etiqueta: "Hora de inicio recomendada", tipo: "time" },
    { nombre: "hora_fin_recomendada", etiqueta: "Hora de fin recomendada", tipo: "time", validar: (v, t) => (v && t.hora_inicio_recomendada && v <= t.hora_inicio_recomendada ? "Debe ser posterior a la hora de inicio." : null) },
    { nombre: "restricciones_medicas", etiqueta: "Restricciones médicas", tipo: "textarea" },
    { nombre: "accesibilidad_universal", etiqueta: "Accesibilidad universal", tipo: "textarea" },
    { nombre: "indumentaria_obligatoria", etiqueta: "Indumentaria obligatoria", tipo: "textarea", ancho: "completo" },
  ] },
  { ruta: "condicion-comercial", titulo: "Condición comercial", singular: "condición comercial", campos: [
    { nombre: "porcentaje_anticipo", etiqueta: "Anticipo (%)", tipo: "number", min: 0, max: 100, paso: "0.01" },
    { nombre: "dias_anticipacion_reserva", etiqueta: "Días de anticipación para reservar", tipo: "number", min: 0, max: 365 },
    { nombre: "porcentaje_comision_aliados", etiqueta: "Comisión para aliados (%)", tipo: "number", min: 0, max: 100, paso: "0.01" },
    { nombre: "permite_reprogramacion_clima", etiqueta: "Permite reprogramar por clima", tipo: "checkbox" },
    { nombre: "servicios_no_incluidos", etiqueta: "Servicios no incluidos", tipo: "textarea" },
    { nombre: "recomendaciones_visitante", etiqueta: "Recomendaciones al visitante", tipo: "textarea" },
    { nombre: "politica_reserva_cancelacion", etiqueta: "Política de reserva y cancelación", tipo: "textarea", ancho: "completo" },
  ] },
];

/** Partes del recorrido con id propio: se gestionan en el CRUD genérico filtrado por recorrido. */
export const PARTES_RECORRIDO = [
  ["turismo-estaciones", "Estaciones del guion"],
  ["turismo-tarifas", "Tarifas"],
  ["turismo-momentos", "Momentos destacados (máx. 3)"],
  ["turismo-articulaciones", "Articulaciones potenciales"],
];

export const ESTADOS_RECORRIDO = [["BORRADOR", "Borrador"], ["VALIDADO", "Validado"], ["PUBLICADO", "Publicado"], ["INACTIVO", "Inactivo"]];
