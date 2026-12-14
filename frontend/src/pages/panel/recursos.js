/**
 * Configuración de los módulos de gestión (CRUD genérico del panel).
 * Cada recurso define su endpoint, permiso requerido, columnas de la tabla, campos del formulario con
 * sus validaciones y acciones adicionales. La página Gestion.jsx construye la interfaz a partir de esto.
 */
import { BedDouble, CalendarRange, FileText, FolderTree, Hotel, Luggage, MapPin, MessageSquareText, Mountain, Percent, ShieldCheck, UserCog, Users } from "lucide-react";

import api, { descargarArchivo } from "../../api/cliente";
import { hoyISO } from "../../utils/formato";
import { TIPOS_DOCUMENTO } from "../../utils/validacion";
import { RECURSOS_TURISMO } from "./turismo/config";

const SI_NO = { tipo: "booleano" };
const soloMiosParaOperador = (usuario) => (usuario.rol === "OPERADOR" ? { mios: true } : {});
// Un operador solo puede usar elementos propios o globales (sin operador)
const propiosOGlobales = (opcion, usuario) => usuario.rol !== "OPERADOR" || !opcion.operador || opcion.operador === usuario.operador?.id;
const ids = (lista) => (lista || []).map((x) => (typeof x === "object" ? x.id : x));

export const OPCIONES = {
  tiposHabitacion: [["SENCILLA", "Sencilla"], ["DOBLE", "Doble"], ["TRIPLE", "Triple"], ["FAMILIAR", "Familiar"], ["SUITE", "Suite"]],
  temporadas: [["BAJA", "Baja"], ["MEDIA", "Media"], ["ALTA", "Alta"]],
  tiposActividad: [
    ["AVENTURA", "Aventura"], ["CULTURAL", "Cultural"], ["NATURALEZA", "Naturaleza"], ["GASTRONOMIA", "Gastronomía"],
    ["RELAX", "Relax"], ["NAUTICA", "Náutica"], ["CITY_TOUR", "City tour"],
  ],
};

export const RECURSOS = {
  paquetes: {
    clave: "paquetes", titulo: "Paquetes", singular: "paquete", endpoint: "/paquetes/", permiso: "paquetes.gestionar", icono: Luggage,
    parametros: soloMiosParaOperador, galeria: true,
    columnas: [
      { campo: "nombre", titulo: "Paquete" },
      { campo: "operador_nombre", titulo: "Operador", soloAdmin: true },
      { campo: "precio_persona", titulo: "Precio", tipo: "dinero" },
      { campo: "duracion_dias", titulo: "Días" },
      { campo: "estado", titulo: "Estado", tipo: "estado", texto: "estado_display" },
    ],
    campos: [
      { nombre: "operador", etiqueta: "Operador", tipo: "select", soloAdmin: true, requerido: true, opciones: { endpoint: "/operadores/", params: { aprobado: true, page_size: 200 }, texto: "razon_social" } },
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 150 },
      { nombre: "descripcion_corta", etiqueta: "Descripción corta", requerido: true, max: 255 },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", requerido: true, ancho: "completo" },
      { nombre: "precio_persona", etiqueta: "Precio por persona (COP)", tipo: "number", requerido: true, min: 1 },
      { nombre: "personas_minimas", etiqueta: "Personas mínimas", tipo: "number", min: 1, max: 50, inicial: 1 },
      { nombre: "duracion_dias", etiqueta: "Duración (días)", tipo: "number", requerido: true, min: 1, max: 60 },
      { nombre: "noches", etiqueta: "Noches", tipo: "number", requerido: true, min: 0, max: 60, validar: (v, t) => (Number(v) > Number(t.duracion_dias) ? "Las noches no pueden superar los días." : null) },
      { nombre: "destinos", etiqueta: "Destinos", tipo: "multiselect", requerido: true, ancho: "completo", opciones: { endpoint: "/destinos/", params: { page_size: 200 } } },
      { nombre: "actividades", etiqueta: "Actividades incluidas", tipo: "multiselect", ancho: "completo", opciones: { endpoint: "/actividades/", params: { page_size: 200 }, filtrar: propiosOGlobales, texto: (o) => `${o.nombre} (${o.destino_nombre})` } },
      { nombre: "hoteles", etiqueta: "Hoteles", tipo: "hoteles", ancho: "completo", opciones: { endpoint: "/hoteles/", params: { page_size: 200 }, filtrar: propiosOGlobales, texto: (o) => `${o.nombre} (${o.destino_nombre})` } },
      { nombre: "seguros", etiqueta: "Seguros ofrecidos", tipo: "multiselect", ancho: "completo", opciones: { endpoint: "/seguros/", params: { page_size: 200 } } },
      { nombre: "incluye", etiqueta: "Incluye (uno por línea)", tipo: "textarea" },
      { nombre: "no_incluye", etiqueta: "No incluye (uno por línea)", tipo: "textarea" },
      { nombre: "recomendaciones", etiqueta: "Recomendaciones", tipo: "textarea", ancho: "completo" },
      { nombre: "estado", etiqueta: "Estado", tipo: "select", requerido: true, inicial: "BORRADOR", valores: [["BORRADOR", "Borrador"], ["PUBLICADO", "Publicado"], ["INACTIVO", "Inactivo"]] },
      { nombre: "destacado", etiqueta: "Destacado en la página principal", tipo: "checkbox", soloAdmin: true },
    ],
    paraEditar: (d) => ({
      ...d, operador: d.operador?.id ?? d.operador, destinos: ids(d.destinos), actividades: ids(d.actividades), seguros: ids(d.seguros),
      hoteles: (d.hoteles || []).map((h) => ({ hotel: h.hotel.id, noches: h.noches, tipo_habitacion: h.tipo_habitacion })),
    }),
    acciones: [
      { texto: "Salidas", icono: CalendarRange, ruta: (f) => `/panel/gestion/salidas?paquete=${f.id}` },
      { texto: "Itinerario", icono: FileText, ruta: (f) => `/panel/paquetes/${f.id}/itinerario` },
    ],
  },
  salidas: {
    clave: "salidas", titulo: "Salidas y cupos", singular: "salida", femenino: true, endpoint: "/salidas/", permiso: "paquetes.gestionar", icono: CalendarRange,
    parametros: soloMiosParaOperador, filtroDesdeUrl: ["paquete"], orden: "-fecha_salida",
    columnas: [
      { campo: "paquete_nombre", titulo: "Paquete" },
      { campo: "fecha_salida", titulo: "Salida", tipo: "fecha" },
      { campo: "fecha_regreso", titulo: "Regreso", tipo: "fecha" },
      { campo: "cupos_totales", titulo: "Cupos" },
      { campo: "cupos_disponibles", titulo: "Disponibles" },
      { campo: "activa", titulo: "Activa", ...SI_NO },
    ],
    campos: [
      { nombre: "paquete", etiqueta: "Paquete", tipo: "select", requerido: true, opciones: { endpoint: "/paquetes/", params: (u) => ({ page_size: 200, ...soloMiosParaOperador(u) }) } },
      { nombre: "fecha_salida", etiqueta: "Fecha de salida", tipo: "date", requerido: true, futura: true },
      { nombre: "cupos_totales", etiqueta: "Cupos totales", tipo: "number", requerido: true, min: 1, max: 500 },
      { nombre: "activa", etiqueta: "Activa (disponible para reservar)", tipo: "checkbox", inicial: true },
    ],
  },
  destinos: {
    clave: "destinos", titulo: "Destinos", singular: "destino", endpoint: "/destinos/", permiso: "destinos.gestionar", icono: MapPin, galeria: true,
    columnas: [
      { campo: "nombre", titulo: "Destino" },
      { campo: "categoria_nombre", titulo: "Categoría" },
      { campo: "departamento", titulo: "Departamento" },
      { campo: "destacado", titulo: "Destacado", ...SI_NO },
      { campo: "activo", titulo: "Activo", ...SI_NO },
    ],
    campos: [
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 120 },
      { nombre: "categoria", etiqueta: "Categoría", tipo: "select", requerido: true, opciones: { endpoint: "/categorias/" } },
      { nombre: "descripcion_corta", etiqueta: "Descripción corta", requerido: true, max: 255, ancho: "completo" },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", requerido: true, ancho: "completo" },
      { nombre: "ciudad", etiqueta: "Ciudad / municipio", requerido: true, max: 100 },
      { nombre: "departamento", etiqueta: "Departamento", requerido: true, max: 100 },
      { nombre: "latitud", etiqueta: "Latitud", tipo: "number", min: -90, max: 90, paso: "any", ayuda: "Ej: 10.391049 (opcional)" },
      { nombre: "longitud", etiqueta: "Longitud", tipo: "number", min: -180, max: 180, paso: "any", ayuda: "Ej: -75.479426 (opcional)" },
      { nombre: "clima", etiqueta: "Clima", max: 100 },
      { nombre: "mejor_epoca", etiqueta: "Mejor época para visitar", max: 100 },
      { nombre: "destacado", etiqueta: "Destacado", tipo: "checkbox" },
      { nombre: "activo", etiqueta: "Activo (visible al público)", tipo: "checkbox", inicial: true },
    ],
  },
  categorias: {
    clave: "categorias", titulo: "Categorías", singular: "categoría", femenino: true, endpoint: "/categorias/", permiso: "destinos.gestionar", icono: FolderTree, sinPaginacion: true,
    columnas: [{ campo: "nombre", titulo: "Categoría" }, { campo: "total_destinos", titulo: "Destinos" }, { campo: "activa", titulo: "Activa", ...SI_NO }],
    campos: [
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 80 },
      { nombre: "icono", etiqueta: "Ícono (nombre de lucide)", max: 50, ayuda: "Ej: palmtree, mountain, landmark" },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", ancho: "completo" },
      { nombre: "activa", etiqueta: "Activa", tipo: "checkbox", inicial: true },
    ],
  },
  hoteles: {
    clave: "hoteles", titulo: "Hoteles", singular: "hotel", endpoint: "/hoteles/", permiso: "servicios.gestionar", icono: Hotel, parametros: soloMiosParaOperador,
    columnas: [
      { campo: "nombre", titulo: "Hotel" },
      { campo: "destino_nombre", titulo: "Destino" },
      { campo: "estrellas", titulo: "Estrellas" },
      { campo: "precio_desde", titulo: "Desde / noche", tipo: "dinero" },
      { campo: "activo", titulo: "Activo", ...SI_NO },
    ],
    campos: [
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 150 },
      { nombre: "destino", etiqueta: "Destino", tipo: "select", requerido: true, opciones: { endpoint: "/destinos/", params: { page_size: 200 } } },
      { nombre: "estrellas", etiqueta: "Estrellas", tipo: "number", requerido: true, min: 1, max: 5, inicial: 3 },
      { nombre: "direccion", etiqueta: "Dirección", max: 200 },
      { nombre: "telefono", etiqueta: "Teléfono", tipo: "tel", patron: [/^\+?\d{7,15}$/, "Solo números (7 a 15 dígitos)."] },
      { nombre: "email", etiqueta: "Correo", tipo: "email" },
      { nombre: "comodidades", etiqueta: "Comodidades (separadas por coma)", ancho: "completo" },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", ancho: "completo" },
      { nombre: "imagen_externa", etiqueta: "URL de la imagen", tipo: "url", ancho: "completo" },
      { nombre: "activo", etiqueta: "Activo", tipo: "checkbox", inicial: true },
    ],
    acciones: [{ texto: "Tarifas", icono: BedDouble, ruta: (f) => `/panel/gestion/tarifas?hotel=${f.id}` }],
  },
  tarifas: {
    clave: "tarifas", titulo: "Tarifas de hotel", singular: "tarifa", femenino: true, endpoint: "/tarifas-hotel/", permiso: "servicios.gestionar", icono: BedDouble, filtroDesdeUrl: ["hotel"], oculto: true,
    columnas: [
      { campo: "tipo_habitacion_display", titulo: "Habitación" },
      { campo: "temporada_display", titulo: "Temporada" },
      { campo: "capacidad", titulo: "Capacidad" },
      { campo: "precio_noche", titulo: "Precio noche", tipo: "dinero" },
      { campo: "habitaciones_disponibles", titulo: "Disponibles" },
      { campo: "disponible", titulo: "Disponible", ...SI_NO },
    ],
    campos: [
      { nombre: "hotel", etiqueta: "Hotel", tipo: "select", requerido: true, opciones: { endpoint: "/hoteles/", params: (u) => ({ page_size: 200, ...soloMiosParaOperador(u) }) } },
      { nombre: "tipo_habitacion", etiqueta: "Tipo de habitación", tipo: "select", requerido: true, valores: OPCIONES.tiposHabitacion },
      { nombre: "temporada", etiqueta: "Temporada", tipo: "select", requerido: true, valores: OPCIONES.temporadas, inicial: "MEDIA" },
      { nombre: "capacidad", etiqueta: "Capacidad (personas)", tipo: "number", requerido: true, min: 1, max: 20 },
      { nombre: "precio_noche", etiqueta: "Precio por noche (COP)", tipo: "number", requerido: true, min: 1 },
      { nombre: "habitaciones_disponibles", etiqueta: "Habitaciones disponibles", tipo: "number", requerido: true, min: 0 },
      { nombre: "disponible", etiqueta: "Disponible", tipo: "checkbox", inicial: true },
    ],
  },
  actividades: {
    clave: "actividades", titulo: "Actividades", singular: "actividad", femenino: true, endpoint: "/actividades/", permiso: "servicios.gestionar", icono: Mountain, parametros: soloMiosParaOperador,
    columnas: [
      { campo: "nombre", titulo: "Actividad" },
      { campo: "destino_nombre", titulo: "Destino" },
      { campo: "tipo_display", titulo: "Tipo" },
      { campo: "precio", titulo: "Precio", tipo: "dinero" },
      { campo: "activo", titulo: "Activa", ...SI_NO },
    ],
    campos: [
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 150 },
      { nombre: "destino", etiqueta: "Destino", tipo: "select", requerido: true, opciones: { endpoint: "/destinos/", params: { page_size: 200 } } },
      { nombre: "tipo", etiqueta: "Tipo", tipo: "select", requerido: true, valores: OPCIONES.tiposActividad },
      { nombre: "precio", etiqueta: "Precio por persona (COP)", tipo: "number", requerido: true, min: 0 },
      { nombre: "duracion_minutos", etiqueta: "Duración (minutos)", tipo: "number", requerido: true, min: 15, inicial: 60 },
      { nombre: "hora_inicio", etiqueta: "Hora de inicio", tipo: "time" },
      { nombre: "horario", etiqueta: "Horario / días", max: 120 },
      { nombre: "cupo_maximo", etiqueta: "Cupo máximo", tipo: "number", min: 1, inicial: 20 },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", ancho: "completo" },
      { nombre: "incluye", etiqueta: "Incluye", tipo: "textarea", ancho: "completo" },
      { nombre: "imagen_externa", etiqueta: "URL de la imagen", tipo: "url", ancho: "completo" },
      { nombre: "activo", etiqueta: "Activa", tipo: "checkbox", inicial: true },
    ],
  },
  ofertas: {
    clave: "ofertas", titulo: "Ofertas", singular: "oferta", femenino: true, endpoint: "/ofertas/", permiso: "ofertas.gestionar", icono: Percent, parametros: soloMiosParaOperador,
    columnas: [
      { campo: "titulo", titulo: "Oferta" },
      { campo: "etiqueta", titulo: "Descuento" },
      { campo: "fecha_inicio", titulo: "Desde", tipo: "fecha" },
      { campo: "fecha_fin", titulo: "Hasta", tipo: "fecha" },
      { campo: "estado", titulo: "Estado", tipo: "estado" },
    ],
    campos: [
      { nombre: "titulo", etiqueta: "Título", requerido: true, max: 150, ancho: "completo" },
      { nombre: "tipo_descuento", etiqueta: "Tipo de descuento", tipo: "select", requerido: true, valores: [["PORCENTAJE", "Porcentaje (%)"], ["VALOR_FIJO", "Valor fijo por persona (COP)"]] },
      { nombre: "valor", etiqueta: "Valor del descuento", tipo: "number", requerido: true, min: 1, validar: (v, t) => (t.tipo_descuento === "PORCENTAJE" && Number(v) > 100 ? "El porcentaje no puede ser mayor a 100." : null) },
      { nombre: "fecha_inicio", etiqueta: "Fecha de inicio", tipo: "date", requerido: true },
      { nombre: "fecha_fin", etiqueta: "Fecha de fin", tipo: "date", requerido: true, validar: (v, t) => (v && t.fecha_inicio && v < t.fecha_inicio ? "Debe ser igual o posterior al inicio." : null) },
      { nombre: "paquetes", etiqueta: "Paquetes en promoción", tipo: "multiselect", requerido: true, ancho: "completo", opciones: { endpoint: "/paquetes/", params: (u) => ({ page_size: 200, ...soloMiosParaOperador(u) }) } },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", ancho: "completo" },
      { nombre: "imagen_externa", etiqueta: "URL de la imagen", tipo: "url", ancho: "completo" },
      { nombre: "destacada", etiqueta: "Destacada en la página principal", tipo: "checkbox", soloAdmin: true },
      { nombre: "activa", etiqueta: "Activa", tipo: "checkbox", inicial: true },
    ],
    paraEditar: (d) => ({ ...d, paquetes: ids(d.paquetes) }),
  },
  seguros: {
    clave: "seguros", titulo: "Seguros", singular: "seguro", endpoint: "/seguros/", permiso: "seguros.gestionar", icono: ShieldCheck,
    columnas: [
      { campo: "nombre", titulo: "Seguro" },
      { campo: "aseguradora", titulo: "Aseguradora" },
      { campo: "costo", titulo: "Costo", tipo: "dinero" },
      { campo: "tipo_cobro_display", titulo: "Cobro" },
      { campo: "activo", titulo: "Activo", ...SI_NO },
    ],
    campos: [
      { nombre: "nombre", etiqueta: "Nombre", requerido: true, max: 120 },
      { nombre: "aseguradora", etiqueta: "Aseguradora", requerido: true, max: 120 },
      { nombre: "tipo_cobro", etiqueta: "Tipo de cobro", tipo: "select", requerido: true, valores: [["POR_PERSONA", "Por persona"], ["POR_PERSONA_DIA", "Por persona por día"]] },
      { nombre: "costo", etiqueta: "Costo (COP)", tipo: "number", requerido: true, min: 0 },
      { nombre: "valor_asegurado", etiqueta: "Valor asegurado (COP)", tipo: "number", min: 0 },
      { nombre: "cobertura", etiqueta: "Cobertura", tipo: "textarea", requerido: true, ancho: "completo" },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", ancho: "completo" },
      { nombre: "activo", etiqueta: "Activo", tipo: "checkbox", inicial: true },
    ],
  },
  cotizaciones: {
    clave: "cotizaciones", titulo: "Cotizaciones", singular: "cotización", femenino: true, endpoint: "/cotizaciones/", permiso: "cotizaciones.gestionar", icono: FileText,
    columnas: [
      { campo: "codigo", titulo: "Código" },
      { campo: "nombre_cliente", titulo: "Cliente" },
      { campo: "paquete_nombre", titulo: "Paquete" },
      { campo: "num_personas", titulo: "Personas" },
      { campo: "total", titulo: "Total", tipo: "dinero" },
      { campo: "estado", titulo: "Estado", tipo: "estado", texto: "estado_display" },
    ],
    campos: [
      { nombre: "paquete", etiqueta: "Paquete", tipo: "select", requerido: true, opciones: { endpoint: "/paquetes/", params: (u) => ({ page_size: 200, ...soloMiosParaOperador(u) }) } },
      { nombre: "num_personas", etiqueta: "Número de personas", tipo: "number", requerido: true, min: 1, max: 200, inicial: 2 },
      { nombre: "nombre_cliente", etiqueta: "Nombre del cliente o empresa", requerido: true, max: 150 },
      { nombre: "email_cliente", etiqueta: "Correo del cliente", tipo: "email", requerido: true },
      { nombre: "telefono_cliente", etiqueta: "Teléfono", tipo: "tel", patron: [/^\+?\d{7,15}$/, "Solo números (7 a 15 dígitos)."] },
      { nombre: "seguro", etiqueta: "Seguro por viajero (opcional)", tipo: "select", opcional: true, opciones: { endpoint: "/seguros/", params: { page_size: 200 } } },
      { nombre: "vigencia_hasta", etiqueta: "Válida hasta", tipo: "date", futura: true, ayuda: "Por defecto: 15 días" },
      { nombre: "observaciones", etiqueta: "Observaciones", tipo: "textarea", ancho: "completo" },
    ],
    acciones: [
      { texto: "PDF", icono: FileText, ejecutar: (f) => descargarArchivo(`/cotizaciones/${f.id}/pdf/`, {}, `${f.codigo}.pdf`), sinRecargar: true },
      { texto: "Enviar por correo", visible: (f) => ["BORRADOR", "ENVIADA"].includes(f.estado), ejecutar: (f) => api.post(`/cotizaciones/${f.id}/enviar/`), exito: "Cotización enviada al correo del cliente." },
      { texto: "Aceptada", visible: (f) => f.estado === "ENVIADA", ejecutar: (f) => api.post(`/cotizaciones/${f.id}/cambiar-estado/`, { estado: "ACEPTADA" }) },
      { texto: "Rechazada", visible: (f) => f.estado === "ENVIADA", ejecutar: (f) => api.post(`/cotizaciones/${f.id}/cambiar-estado/`, { estado: "RECHAZADA" }) },
      {
        texto: "Convertir en reserva",
        visible: (f) => ["BORRADOR", "ENVIADA", "ACEPTADA"].includes(f.estado) && f.vigencia_hasta >= hoyISO(),
        ruta: (f) => `/panel/cotizaciones/${f.id}/convertir`,
      },
      { texto: "Ver reserva", visible: (f) => f.estado === "CONVERTIDA" && Boolean(f.reserva), ruta: (f) => `/panel/reservas/${f.reserva}` },
    ],
  },
  capacitaciones: {
    clave: "capacitaciones", titulo: "Gestionar capacitaciones", singular: "capacitación", femenino: true, endpoint: "/capacitaciones/", permiso: "capacitaciones.gestionar", icono: Users, orden: "-fecha",
    columnas: [
      { campo: "titulo", titulo: "Capacitación" },
      { campo: "fecha", titulo: "Fecha", tipo: "fecha" },
      { campo: "dirigida_a_display", titulo: "Dirigida a" },
      { campo: "inscritos", titulo: "Inscritos" },
      { campo: "estado", titulo: "Estado", tipo: "estado", texto: "estado_display" },
    ],
    campos: [
      { nombre: "titulo", etiqueta: "Título", requerido: true, max: 150, ancho: "completo" },
      { nombre: "instructor", etiqueta: "Instructor", requerido: true, max: 120 },
      { nombre: "dirigida_a", etiqueta: "Dirigida a", tipo: "select", requerido: true, valores: [["TODOS", "Operadores y clientes"], ["OPERADORES", "Operadores"], ["CLIENTES", "Clientes"]] },
      { nombre: "modalidad", etiqueta: "Modalidad", tipo: "select", requerido: true, valores: [["VIRTUAL", "Virtual"], ["PRESENCIAL", "Presencial"]] },
      { nombre: "lugar", etiqueta: "Lugar (presencial)", max: 200, validar: (v, t) => (t.modalidad === "PRESENCIAL" && !v ? "Indique el lugar." : null) },
      { nombre: "enlace", etiqueta: "Enlace (virtual)", tipo: "url", validar: (v, t) => (t.modalidad === "VIRTUAL" && !v ? "Indique el enlace de la reunión." : null) },
      { nombre: "fecha", etiqueta: "Fecha", tipo: "date", requerido: true },
      { nombre: "hora_inicio", etiqueta: "Hora de inicio", tipo: "time", requerido: true },
      { nombre: "hora_fin", etiqueta: "Hora de fin", tipo: "time", requerido: true, validar: (v, t) => (v && t.hora_inicio && v <= t.hora_inicio ? "Debe ser posterior a la hora de inicio." : null) },
      { nombre: "cupo", etiqueta: "Cupo", tipo: "number", requerido: true, min: 1, inicial: 30 },
      { nombre: "estado", etiqueta: "Estado", tipo: "select", requerido: true, inicial: "PROGRAMADA", valores: [["PROGRAMADA", "Programada"], ["FINALIZADA", "Finalizada"], ["CANCELADA", "Cancelada"]] },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", requerido: true, ancho: "completo" },
    ],
    acciones: [{ texto: "Asistencia", icono: Users, ruta: (f) => `/panel/capacitaciones/${f.id}` }],
  },
  preguntas: {
    clave: "preguntas", titulo: "Chatbot: preguntas", singular: "pregunta frecuente", femenino: true, endpoint: "/chatbot/preguntas/", permiso: "chatbot.gestionar", icono: MessageSquareText,
    columnas: [{ campo: "pregunta", titulo: "Pregunta" }, { campo: "categoria", titulo: "Categoría" }, { campo: "activa", titulo: "Activa", ...SI_NO }],
    campos: [
      { nombre: "pregunta", etiqueta: "Pregunta", requerido: true, max: 200, ancho: "completo" },
      { nombre: "respuesta", etiqueta: "Respuesta del chatbot", tipo: "textarea", requerido: true, ancho: "completo" },
      { nombre: "palabras_clave", etiqueta: "Palabras clave (separadas por coma)", requerido: true, max: 300, ancho: "completo", ayuda: "Ej: cancelar, cancelación, reembolso" },
      { nombre: "categoria", etiqueta: "Categoría", max: 60 },
      { nombre: "orden", etiqueta: "Orden", tipo: "number", min: 0, inicial: 0 },
      { nombre: "activa", etiqueta: "Activa", tipo: "checkbox", inicial: true },
    ],
  },
  usuarios: {
    clave: "usuarios", titulo: "Usuarios", singular: "usuario", endpoint: "/usuarios/", permiso: "usuarios.gestionar", icono: UserCog, sinEliminar: true,
    columnas: [
      { campo: "nombre_completo", titulo: "Nombre" },
      { campo: "email", titulo: "Correo" },
      { campo: "rol_nombre", titulo: "Rol" },
      { campo: "is_active", titulo: "Activo", ...SI_NO },
    ],
    campos: [
      { nombre: "first_name", etiqueta: "Nombres", requerido: true, max: 150 },
      { nombre: "last_name", etiqueta: "Apellidos", requerido: true, max: 150 },
      { nombre: "email", etiqueta: "Correo", tipo: "email", requerido: true },
      { nombre: "rol", etiqueta: "Rol", tipo: "select", requerido: true, inicial: "CLIENTE", valores: [["CLIENTE", "Cliente"], ["OPERADOR", "Operador turístico"], ["ADMIN", "Administrador"]] },
      { nombre: "tipo_documento", etiqueta: "Tipo de documento", tipo: "select", inicial: "CC", valores: TIPOS_DOCUMENTO },
      { nombre: "numero_documento", etiqueta: "Número de documento", patron: [/^[A-Za-z0-9-]{4,20}$/, "4 a 20 letras, números o guiones."] },
      { nombre: "telefono", etiqueta: "Teléfono", tipo: "tel", patron: [/^\+?\d{7,15}$/, "Solo números (7 a 15 dígitos)."] },
      { nombre: "password", etiqueta: "Contraseña inicial", tipo: "password", soloCrear: true, requerido: true, min: 8 },
    ],
    acciones: [
      { texto: "Desactivar", visible: (f) => f.is_active, ejecutar: (f) => api.post(`/usuarios/${f.id}/desactivar/`), confirmar: "¿Desactivar este usuario? No podrá iniciar sesión." },
      { texto: "Activar", visible: (f) => !f.is_active, ejecutar: (f) => api.post(`/usuarios/${f.id}/activar/`) },
    ],
  },
  operadores: {
    clave: "operadores", titulo: "Operadores", singular: "operador", endpoint: "/operadores/", permiso: "usuarios.gestionar", icono: Users, sinCrear: true, sinEliminar: true,
    columnas: [
      { campo: "razon_social", titulo: "Empresa" },
      { campo: "nit", titulo: "NIT" },
      { campo: "usuario_email", titulo: "Correo" },
      { campo: "total_paquetes", titulo: "Paquetes" },
      { campo: "aprobado", titulo: "Aprobado", ...SI_NO },
    ],
    campos: [
      { nombre: "razon_social", etiqueta: "Razón social", requerido: true, max: 150 },
      { nombre: "nit", etiqueta: "NIT", requerido: true, patron: [/^\d{6,12}(-\d)?$/, "Formato: 900123456-1"] },
      { nombre: "rnt", etiqueta: "Registro Nacional de Turismo (RNT)", max: 30 },
      { nombre: "ciudad", etiqueta: "Ciudad", max: 100 },
      { nombre: "telefono", etiqueta: "Teléfono", tipo: "tel", patron: [/^\+?\d{7,15}$/, "Solo números (7 a 15 dígitos)."] },
      { nombre: "whatsapp", etiqueta: "WhatsApp (con indicativo)", patron: [/^\d{10,15}$/, "Ej: 573001234567"] },
      { nombre: "email_contacto", etiqueta: "Correo de contacto", tipo: "email" },
      { nombre: "descripcion", etiqueta: "Descripción", tipo: "textarea", ancho: "completo" },
    ],
    acciones: [
      { texto: "Aprobar", visible: (f) => !f.aprobado, ejecutar: (f) => api.post(`/operadores/${f.id}/aprobar/`), exito: "Operador aprobado. Se le envió un correo." },
      { texto: "Revocar", visible: (f) => f.aprobado, ejecutar: (f) => api.post(`/operadores/${f.id}/revocar/`), confirmar: "¿Revocar la aprobación? Sus paquetes dejarán de publicarse." },
    ],
  },
  // Módulo de turismo de naturaleza (Madrevieja Videles): se abre desde /panel/turismo
  ...RECURSOS_TURISMO,
};
