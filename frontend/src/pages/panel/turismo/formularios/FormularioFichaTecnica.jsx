import { Plus, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";

import api, { erroresDeCampos, mensajeError } from "../../../../api/cliente";
import { Alerta, EstadoCarga } from "../../../../components/ui";
import { useApi } from "../../../../hooks/useApi";
import { hoyISO } from "../../../../utils/formato";
import { BarraFormulario, EstadoDiligenciamiento, ResumenErrores, num, vacio } from "./comun";
import {
  Bloque, EncabezadoDocumento, Fila, Linea, Marca, Opcion, Seleccion, TablaTarifas, TARIFAS_FORMATO, Texto,
  errorTarifas, horaCorta, irAlPrimerError,
} from "./Documento";

const RUTA = "/panel/turismo/formularios/ficha-tecnica";

/** Estaciones del guion tal como vienen en el formato (0 bienvenida ... 4 cierre). */
const ESTACIONES_FORMATO = [
  { numero_orden: 0, tipo: "BIENVENIDA", nombre: "Bienvenida", minuto_inicio: 0, minuto_fin: 15, sector_lugar: "Punto de encuentro",
    recurso_focal: "Acogida comunitaria, lectura del paisaje y acuerdo de mínimo impacto.",
    tema_guion: "Charla de inducción, verificación de equipo, saludo identitario y normas ambientales.", tecnica_interpretativa: "",
    prestador_responsable: "", apoyo_didactico: "Mapa del recorrido" },
  ...[1, 2, 3].map((n) => ({ numero_orden: n, tipo: "INTERMEDIA", nombre: "", minuto_inicio: "", minuto_fin: "", sector_lugar: "",
    recurso_focal: "", tema_guion: "", tecnica_interpretativa: "", prestador_responsable: "", apoyo_didactico: "" })),
  { numero_orden: 4, tipo: "CIERRE", nombre: "Cierre", minuto_inicio: "", minuto_fin: "", sector_lugar: "Punto de retorno",
    recurso_focal: "Reflexión de cierre, compromiso de conservación y evaluación.",
    tema_guion: "Círculo de la palabra, retroalimentación de calidad y despedida.", tecnica_interpretativa: "",
    prestador_responsable: "", apoyo_didactico: "Encuesta QR/física" },
];
const EJEMPLOS = {
  1: ["Ej. Espejo de agua / Bosque ripario / Huerto agroecológico", "Pregunta detonadora, observación sensorial, historia del humedal y su función ecológica", "Binoculares / Lupa"],
  2: ["Ej. Avistamiento de aves endémicas y migratorias / Flora nativa", "Relato sobre biodiversidad, relaciones ecológicas y saberes tradicionales asociados", "Guía de aves"],
  3: ["Ej. Muestra gastronómica local / Artesanía / Práctica sostenible", "Experiencia práctica participativa: degustación, siembra o intercambio de saberes", "Insumos locales"],
};
const INDUMENTARIA = "Calzado cerrado con suela de agarre (o botas pantaneras según época), ropa cómoda de secado rápido y colores neutros (evitar colores fluorescentes), sombrero/gorra, bloqueador biodegradable, repelente, botella reutilizable.";
const LETRA_NIVEL = { ALTO: "A", MEDIO: "M", BAJO: "B" };

const VACIO = {
  recorrido_id: null, fecha: hoyISO(), nombre_comercial: "", ejes: {}, modalidad: "INDIVIDUAL", prestador_lider: "",
  aliados: [], ecosistema_sector: "Madrevieja Videles", punto_inicio: "", punto_finalizacion: "", latitud: "", longitud: "",
  accesos: [], horas: "", minutos: "", distancia_km: "", altitud_minima: "", altitud_maxima: "", desnivel: "",
  nivel_dificultad: "", grupo_min: "", grupo_max: "", visitantes_por_guia: "", hora_inicio: "", hora_fin: "",
  temporadas: [], publicos: [], edad_minima: "", restricciones_medicas: "", accesibilidad: "", relato_central: "",
  estaciones: ESTACIONES_FORMATO, talento: {}, equipamiento: {}, indumentaria: INDUMENTARIA, servicios_incluidos: {},
  no_incluye: "", riesgos: {}, requisitos: [], emergencias: {}, sostenibilidad: {}, tarifas_persona: TARIFAS_FORMATO,
  tarifa_neta: "", comision_aliados: "", porcentaje_anticipo: "", dias_anticipacion: "", reprogramacion_clima: null,
  alistamiento: [], elaborado_por: "",
};

const texto = (v) => (v === null || v === undefined ? "" : v);

function desdeApi(datos) {
  const f = { ...VACIO };
  for (const [clave, valor] of Object.entries(datos || {})) if (valor !== null && valor !== undefined && clave in f) f[clave] = valor;
  if (datos.duracion_minutos) {
    f.horas = Math.floor(datos.duracion_minutos / 60);
    f.minutos = datos.duracion_minutos % 60;
  }
  f.hora_inicio = horaCorta(datos.hora_inicio);
  f.hora_fin = horaCorta(datos.hora_fin);
  f.estaciones = datos.estaciones?.length
    ? datos.estaciones.map((e) => Object.fromEntries(Object.entries(e).map(([k, v]) => [k, texto(v)])))
    : ESTACIONES_FORMATO;
  f.tarifas_persona = datos.tarifas_persona?.length
    ? datos.tarifas_persona.map((t) => ({ desde: t.desde, hasta: t.hasta, valor: num(t.valor) }))
    : TARIFAS_FORMATO;
  f.elaborado_por = datos.diligenciamiento?.elaborado_por || "";
  return f;
}

function validar(f) {
  const e = {};
  if (vacio(f.nombre_comercial)) e.nombre_comercial = "Escriba el nombre comercial del recorrido.";
  if (!Object.keys(f.ejes).length) e.ejes = "Marque al menos un eje temático.";
  else if ("OTRO" in f.ejes && vacio(f.ejes.OTRO)) e.ejes = "Especifique el «Otro» eje temático.";
  if (vacio(f.prestador_lider)) e.prestador_lider = "Seleccione el PST líder / ancla.";
  const aliados = f.aliados.map((a) => String(a.prestador));
  if (f.modalidad === "ARTICULADO" && !aliados.filter(Boolean).length) e.aliados = "Un recorrido articulado necesita al menos un prestador aliado.";
  else if (aliados.some((a) => !a)) e.aliados = "Seleccione el PST de cada fila de aliados o quite la fila.";
  else if (aliados.includes(String(f.prestador_lider))) e.aliados = "El PST líder no puede ser también aliado.";
  else if (new Set(aliados).size !== aliados.length) e.aliados = "Hay un prestador aliado repetido.";
  if ((f.latitud === "") !== (f.longitud === "")) e.ubicacion = "Escriba latitud y longitud juntas.";
  else if (f.latitud !== "" && (Math.abs(f.latitud) > 90 || Math.abs(f.longitud) > 180)) e.ubicacion = "Coordenadas fuera de rango (latitud ±90, longitud ±180).";
  const duracion = Number(f.horas || 0) * 60 + Number(f.minutos || 0);
  if (duracion < 1 || Number(f.minutos || 0) > 59) e.duracion = "Indique la duración total (minutos de 0 a 59).";
  if (f.altitud_minima !== "" && f.altitud_maxima !== "" && Number(f.altitud_maxima) < Number(f.altitud_minima)) e.distancia = "La altitud máxima debe ser mayor o igual que la mínima.";
  if ([f.distancia_km, f.desnivel].some((v) => v !== "" && Number(v) < 0)) e.distancia = "La distancia y el desnivel no pueden ser negativos.";
  if (f.grupo_min !== "" && f.grupo_max !== "" && Number(f.grupo_max) < Number(f.grupo_min)) e.capacidad = "El máximo por grupo debe ser mayor o igual que el mínimo.";
  if (f.visitantes_por_guia !== "" && Number(f.visitantes_por_guia) < 1) e.capacidad = "La relación guía / visitantes debe ser de al menos 1.";
  if (f.hora_inicio && f.hora_fin && f.hora_fin <= f.hora_inicio) e.horario = "La hora final de la franja debe ser posterior a la inicial.";
  const ordenes = f.estaciones.map((x) => Number(x.numero_orden));
  if (f.estaciones.some((x) => vacio(x.nombre))) e.estaciones = "Escriba el nombre de cada estación (o quite las que no use).";
  else if (new Set(ordenes).size !== ordenes.length) e.estaciones = "Dos estaciones tienen el mismo número.";
  else if (f.estaciones.some((x) => x.minuto_inicio !== "" && x.minuto_fin !== "" && Number(x.minuto_fin) < Number(x.minuto_inicio))) e.estaciones = "En una estación el minuto final es menor que el inicial.";
  else if (duracion && f.estaciones.some((x) => x.minuto_fin !== "" && Number(x.minuto_fin) > duracion)) e.estaciones = "Una estación termina después de la duración total del recorrido.";
  if ("OTRO" in f.equipamiento && vacio(f.equipamiento.OTRO)) e.equipamiento = "Especifique el «Otro» equipamiento.";
  if ("OTRO" in f.servicios_incluidos && vacio(f.servicios_incluidos.OTRO)) e.servicios_incluidos = "Especifique el «Otro» servicio incluido.";
  if ("APORTE_CONSERVACION" in f.sostenibilidad && vacio(f.sostenibilidad.APORTE_CONSERVACION)) e.sostenibilidad = "Describa la contribución directa a la conservación.";
  if (Object.values(f.emergencias).some((x) => (!vacio(x.telefono) || x.tiempo_traslado !== "" && x.tiempo_traslado !== null && x.tiempo_traslado !== undefined) && vacio(x.nombre))) e.emergencias = "Escriba el nombre de la entidad de emergencia.";
  else if (Object.values(f.emergencias).some((x) => !vacio(x.telefono) && !/^[0-9+ ]{3,20}$/.test(x.telefono))) e.emergencias = "Teléfono de emergencia no válido (solo números).";
  const tarifas = errorTarifas(f.tarifas_persona);
  if (tarifas) e.tarifas_persona = tarifas;
  if ([f.comision_aliados, f.porcentaje_anticipo].some((v) => v !== "" && (Number(v) < 0 || Number(v) > 100))) e.condiciones = "Los porcentajes van de 0 a 100.";
  if (vacio(f.elaborado_por)) e.elaborado_por = "Escriba quién elabora la ficha (PST).";
  return e;
}

function aApi(f) {
  const duracion = Number(f.horas || 0) * 60 + Number(f.minutos || 0);
  return {
    ...f,
    fecha: f.fecha || undefined,
    prestador_lider: num(f.prestador_lider), duracion_minutos: duracion || null, nivel_dificultad: f.nivel_dificultad || null,
    latitud: num(f.latitud), longitud: num(f.longitud), distancia_km: num(f.distancia_km), altitud_minima: num(f.altitud_minima),
    altitud_maxima: num(f.altitud_maxima), desnivel: num(f.desnivel), grupo_min: num(f.grupo_min), grupo_max: num(f.grupo_max),
    visitantes_por_guia: num(f.visitantes_por_guia), hora_inicio: f.hora_inicio || null, hora_fin: f.hora_fin || null,
    edad_minima: num(f.edad_minima), tarifa_neta: num(f.tarifa_neta), comision_aliados: num(f.comision_aliados),
    porcentaje_anticipo: num(f.porcentaje_anticipo), dias_anticipacion: num(f.dias_anticipacion),
    aliados: f.modalidad === "ARTICULADO" ? f.aliados.map((a) => ({ ...a, prestador: num(a.prestador) })) : [],
    estaciones: f.estaciones.map((x) => ({ ...x, numero_orden: Number(x.numero_orden), minuto_inicio: num(x.minuto_inicio),
      minuto_fin: num(x.minuto_fin), prestador_responsable: num(x.prestador_responsable) })),
    talento: Object.fromEntries(Object.entries(f.talento).map(([k, v]) => [k, Number(v) || 1])),
    emergencias: Object.fromEntries(Object.entries(f.emergencias).map(([k, v]) => [k, { ...v, tiempo_traslado: num(v.tiempo_traslado) }])),
  };
}

const FILA_DE = {
  duracion_minutos: "duracion", latitud: "ubicacion", longitud: "ubicacion", altitud_maxima: "distancia", altitud_minima: "distancia",
  distancia_km: "distancia", desnivel: "distancia", grupo_max: "capacidad", grupo_min: "capacidad", visitantes_por_guia: "capacidad",
  hora_fin: "horario", hora_inicio: "horario", comision_aliados: "condiciones", porcentaje_anticipo: "condiciones",
  dias_anticipacion: "condiciones", tarifa_neta: "tarifas_persona",
};

/** FT-TN-MV-01: Ficha técnica de diseño y estandarización de recorridos turísticos. */
export default function FormularioFichaTecnica() {
  const [busqueda] = useSearchParams();
  const navegar = useNavigate();
  const recorridoId = busqueda.get("recorrido");
  const opciones = useApi("/turismo/formularios/opciones/");
  const documento = useApi("/turismo/formularios/ficha-tecnica/", recorridoId ? { recorrido: recorridoId } : {});
  const [f, setF] = useState(VACIO);
  const [errores, setErrores] = useState({});
  const [general, setGeneral] = useState("");
  const [exito, setExito] = useState("");
  const [guardando, setGuardando] = useState(false);

  useEffect(() => {
    if (documento.datos) {
      setF(desdeApi(documento.datos));
      setErrores({});
    }
  }, [documento.datos]);

  const o = opciones.datos;
  const poner = (campo, valor) => setF((a) => ({ ...a, [campo]: valor }));
  const ponerEn = (grupo, clave, valor) => setF((a) => ({ ...a, [grupo]: { ...a[grupo], [clave]: valor } }));
  const alternarLista = (campo, codigo, marcado) => setF((a) => ({ ...a, [campo]: marcado ? [...a[campo], codigo] : a[campo].filter((c) => c !== codigo) }));
  const alternar = (grupo, clave, marcado, valor = "") => setF((a) => {
    const copia = { ...a[grupo] };
    if (marcado) copia[clave] = copia[clave] ?? valor;
    else delete copia[clave];
    return { ...a, [grupo]: copia };
  });
  const ponerEstacion = (i, campo, valor) => poner("estaciones", f.estaciones.map((x, j) => (j === i ? { ...x, [campo]: valor } : x)));
  const ponerAliado = (i, campo, valor) => poner("aliados", f.aliados.map((x, j) => (j === i ? { ...x, [campo]: valor } : x)));

  const prestador = (id) => o?.prestadores.find((p) => String(p.id) === String(id));
  const lider = prestador(f.prestador_lider);
  const totalPersonal = Object.values(f.talento).reduce((a, b) => a + Number(b || 0), 0);
  const recorridosVisibles = o?.recorridos || [];

  async function guardar() {
    setExito("");
    setGeneral("");
    const encontrados = validar(f);
    setErrores(encontrados);
    if (Object.keys(encontrados).length) return irAlPrimerError();
    setGuardando(true);
    try {
      const { data } = await api.post("/turismo/formularios/ficha-tecnica/", aApi(f));
      setExito("Ficha técnica guardada. Quedó diligenciada y lista para que el facilitador / OGD la valide.");
      if (String(data.recorrido_id) !== String(recorridoId)) navegar(`${RUTA}?recorrido=${data.recorrido_id}`, { replace: true });
      else documento.recargar();
      opciones.recargar();
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (error) {
      const porFila = {};
      for (const [clave, mensaje] of Object.entries(erroresDeCampos(error))) porFila[FILA_DE[clave] || clave.split(".")[0]] = mensaje;
      setErrores(porFila);
      setGeneral(Object.keys(porFila).length ? "" : mensajeError(error));
      irAlPrimerError();
    } finally {
      setGuardando(false);
    }
  }

  return (
    <EstadoCarga cargando={(opciones.cargando || documento.cargando) && !o} error={opciones.error || documento.error} recargar={() => { opciones.recargar(); documento.recargar(); }}>
      {o && (
        <div className="mx-auto max-w-6xl">
          <BarraFormulario ruta={RUTA} recorridos={recorridosVisibles} recorridoId={recorridoId} guardando={guardando} onGuardar={guardar} textoGuardar="Guardar ficha técnica" />
          {exito && <Alerta tipo="exito" className="mb-4 print:hidden">{exito}{" "}
            {f.recorrido_id && <Link className="font-semibold underline" to={`/panel/turismo/recorridos/${f.recorrido_id}`}>Ver avance y publicar →</Link>}
          </Alerta>}
          <ResumenErrores errores={errores} general={general} />
          <EstadoDiligenciamiento diligenciamiento={documento.datos?.diligenciamiento} recorridoId={f.recorrido_id} />

          <article className="bg-white p-4 shadow-sm ring-1 ring-slate-200 sm:p-8 print:p-0 print:shadow-none print:ring-0">
            <EncabezadoDocumento
              titulo="Ficha técnica de diseño y estandarización de recorridos turísticos"
              subtitulo="Componente: Fortalecimiento y Estandarización de Productos de Turismo de Naturaleza con Criterios de Calidad, Seguridad e Interpretación Ambiental"
              codigo="FT-TN-MV-01" version="1.0 - 2026"
              extra={<label className="block"><b>Fecha Diligenciamiento:</b><Linea type="date" value={f.fecha} max={hoyISO()} onChange={(e) => poner("fecha", e.target.value)} /></label>}
            />
            <p className="my-4 text-sm text-slate-700">
              <b>Objetivo del instrumento:</b> Documentar, estructurar y estandarizar las variables técnicas, logísticas, interpretativas,
              ambientales y de gestión del riesgo de cada recorrido o experiencia turística diseñada en el ecosistema de la Madrevieja Videles
              y su área de influencia en el Valle del Cauca, aplicable tanto a experiencias individuales como a rutas articuladas entre varios
              Prestadores de Servicios Turísticos (PST).
            </p>

            {/* ---------------- 1 ---------------- */}
            <Bloque titulo="1. Identificación general del recorrido y articulación de prestadores (PST)">
              <Fila etiqueta="Nombre comercial del recorrido / experiencia:" requerido error={errores.nombre_comercial}>
                <Linea value={f.nombre_comercial} maxLength={150} placeholder="Nombre atractivo e identitario vinculado a la Madrevieja Videles" onChange={(e) => poner("nombre_comercial", e.target.value)} aria-label="Nombre comercial del recorrido" />
              </Fila>
              <Fila etiqueta="Eje temático o línea de producto:" requerido error={errores.ejes}>
                <div className="grid gap-1 sm:grid-cols-3">
                  {o.ejes_tematicos.map((x) => (
                    <Marca key={x.codigo} className={x.codigo === "OTRO" ? "sm:col-span-3" : ""} checked={x.codigo in f.ejes}
                      onChange={(e) => alternar("ejes", x.codigo, e.target.checked)}>{x.codigo === "OTRO" ? "Otro (especificar):" : x.nombre}</Marca>
                  ))}
                </div>
                {"OTRO" in f.ejes && <Linea className="w-full" value={f.ejes.OTRO} maxLength={150} onChange={(e) => ponerEn("ejes", "OTRO", e.target.value)} aria-label="Otro eje temático" />}
              </Fila>
              <Fila etiqueta="Modalidad de operación:">
                <div className="flex flex-wrap gap-4">
                  {o.modalidades.map((m) => (
                    <Opcion key={m.codigo} name="modalidad" checked={f.modalidad === m.codigo} onChange={() => poner("modalidad", m.codigo)}>
                      {m.nombre} ({m.codigo === "INDIVIDUAL" ? "un solo PST" : "varios PST integrados en la ruta"})
                    </Opcion>
                  ))}
                </div>
              </Fila>
              <Fila etiqueta="PST Líder / Ancla responsable:" requerido error={errores.prestador_lider}>
                <div className="flex flex-wrap items-baseline gap-x-6 gap-y-2">
                  <label className="inline-flex items-baseline gap-1"><b>Razón social / Nombre:</b>
                    <Seleccion value={f.prestador_lider} onChange={(e) => poner("prestador_lider", e.target.value)} aria-label="PST líder">
                      <option value="">Seleccione…</option>
                      {o.prestadores.map((p) => <option key={p.id} value={p.id}>{p.nombre}</option>)}
                    </Seleccion>
                  </label>
                  <span><b>RNT N.º:</b> {lider?.rnt || "—"}</span>
                  <span><b>Municipio/Vereda:</b> {lider ? [lider.municipio, lider.vereda].filter(Boolean).join(" / ") : "—"}</span>
                </div>
                <p className="text-xs text-slate-500 print:hidden">
                  ¿El PST no aparece? Regístrelo con el <Link className="text-teal-700 underline" to="/panel/turismo/formularios/portafolio">formulario de portafolio</Link>.
                </p>
              </Fila>
              <Fila etiqueta="Prestadores aliados participantes (si es recorrido conjunto):" error={errores.aliados}>
                {f.modalidad !== "ARTICULADO" ? <p className="text-slate-500">No aplica: el recorrido es individual.</p> : (
                  <>
                    {f.aliados.map((a, i) => (
                      <div key={i} className="flex flex-wrap items-baseline gap-2">
                        <b>{i + 1}. PST:</b>
                        <Seleccion value={a.prestador || ""} onChange={(e) => ponerAliado(i, "prestador", e.target.value)} aria-label={`Aliado ${i + 1}`}>
                          <option value="">Seleccione…</option>
                          {o.prestadores.filter((p) => String(p.id) !== String(f.prestador_lider)).map((p) => <option key={p.id} value={p.id}>{p.nombre}</option>)}
                        </Seleccion>
                        <Linea etiqueta="| Rol/Servicio en el recorrido:" className="min-w-56 flex-1" value={a.rol_servicio} maxLength={200} onChange={(e) => ponerAliado(i, "rol_servicio", e.target.value)} />
                        <span><b>| RNT:</b> {prestador(a.prestador)?.rnt || "—"}</span>
                        <button type="button" className="text-slate-400 hover:text-red-600 print:hidden" onClick={() => poner("aliados", f.aliados.filter((_, j) => j !== i))} aria-label="Quitar aliado">
                          <Trash2 className="size-4" />
                        </button>
                      </div>
                    ))}
                    <button type="button" className="inline-flex items-center gap-1 font-medium text-teal-700 hover:underline print:hidden" onClick={() => poner("aliados", [...f.aliados, { prestador: "", rol_servicio: "" }])}>
                      <Plus className="size-4" /> Agregar PST aliado
                    </button>
                  </>
                )}
              </Fila>
              <Fila etiqueta="Ubicación geográfica y punto de encuentro:" error={errores.ubicacion}>
                <div className="grid gap-2 sm:grid-cols-2">
                  <Linea etiqueta="Ecosistema / Sector:" value={f.ecosistema_sector} maxLength={100} onChange={(e) => poner("ecosistema_sector", e.target.value)} />
                  <Linea etiqueta="Punto de inicio:" value={f.punto_inicio} maxLength={200} onChange={(e) => poner("punto_inicio", e.target.value)} />
                  <span className="inline-flex items-baseline gap-1"><b>Coordenadas GPS:</b>
                    <Linea type="number" step="0.000001" ancho="w-28" placeholder="latitud" value={f.latitud} onChange={(e) => poner("latitud", e.target.value)} aria-label="Latitud" />,
                    <Linea type="number" step="0.000001" ancho="w-28" placeholder="longitud" value={f.longitud} onChange={(e) => poner("longitud", e.target.value)} aria-label="Longitud" />
                  </span>
                  <Linea etiqueta="Punto de finalización:" value={f.punto_finalizacion} maxLength={200} onChange={(e) => poner("punto_finalizacion", e.target.value)} />
                </div>
                <div className="flex flex-wrap items-center gap-4"><b>Acceso vial:</b>
                  {o.accesos_viales.map((x) => <Marca key={x.codigo} checked={f.accesos.includes(x.codigo)} onChange={(e) => alternarLista("accesos", x.codigo, e.target.checked)}>{x.nombre}</Marca>)}
                </div>
              </Fila>
            </Bloque>

            {/* ---------------- 2 ---------------- */}
            <Bloque titulo="2. Caracterización técnica, física y de capacidad de carga">
              <Fila etiqueta="Duración total del recorrido:" requerido error={errores.duracion}>
                <span className="inline-flex flex-wrap items-baseline gap-1">
                  <Linea type="number" min={0} max={24} ancho="w-14" value={f.horas} onChange={(e) => poner("horas", e.target.value)} aria-label="Horas" /> Horas /
                  <Linea type="number" min={0} max={59} ancho="w-14" value={f.minutos} onChange={(e) => poner("minutos", e.target.value)} aria-label="Minutos" /> Minutos
                  <span className="text-xs italic text-slate-500">(Incluye inducción, desplazamientos, paradas interpretativas y cierre)</span>
                </span>
              </Fila>
              <Fila etiqueta="Distancia total y altimetría:" error={errores.distancia}>
                <div className="flex flex-wrap items-baseline gap-x-4 gap-y-2">
                  <span>Distancia: <Linea type="number" min={0} step="0.1" ancho="w-16" value={f.distancia_km} onChange={(e) => poner("distancia_km", e.target.value)} aria-label="Distancia en km" /> km</span>
                  <span>Altitud mínima: <Linea type="number" ancho="w-20" value={f.altitud_minima} onChange={(e) => poner("altitud_minima", e.target.value)} aria-label="Altitud mínima" /> m s. n. m.</span>
                  <span>Altitud máxima: <Linea type="number" ancho="w-20" value={f.altitud_maxima} onChange={(e) => poner("altitud_maxima", e.target.value)} aria-label="Altitud máxima" /> m s. n. m.</span>
                  <span>Desnivel: <Linea type="number" min={0} ancho="w-16" value={f.desnivel} onChange={(e) => poner("desnivel", e.target.value)} aria-label="Desnivel" /> m</span>
                </div>
              </Fila>
              <Fila etiqueta="Nivel de dificultad física y técnica:">
                <div className="space-y-1">
                  {o.niveles_dificultad.map((n) => (
                    <Opcion key={n.codigo} name="dificultad" className="flex" checked={f.nivel_dificultad === n.codigo} onChange={() => poner("nivel_dificultad", n.codigo)}>
                      <b>{n.nombre}</b>{" "}
                      {{ BAJO: "(Familiar / terreno plano, sin exigencia técnica)", MODERADO: "(Caminata continua, terreno irregular o húmedo, requiere condición física básica)", MEDIO_ALTO: "(Pendientes, barro, trayectos largos o navegación activa; requiere buen estado físico)" }[n.codigo] || ""}
                    </Opcion>
                  ))}
                </div>
              </Fila>
              <Fila etiqueta="Capacidad de carga y tamaño de grupo:" error={errores.capacidad}>
                <p className="flex flex-wrap items-baseline gap-1">Mínimo de visitantes para operar:
                  <Linea type="number" min={1} ancho="w-14" value={f.grupo_min} onChange={(e) => poner("grupo_min", e.target.value)} aria-label="Mínimo de visitantes" /> pax | Máximo permitido por grupo (capacidad de carga ecológica):
                  <Linea type="number" min={1} ancho="w-14" value={f.grupo_max} onChange={(e) => poner("grupo_max", e.target.value)} aria-label="Máximo de visitantes" /> pax
                </p>
                <p className="flex flex-wrap items-baseline gap-1">Relación Guía / Visitante recomendada: 1 guía por cada
                  <Linea type="number" min={1} ancho="w-14" value={f.visitantes_por_guia} onChange={(e) => poner("visitantes_por_guia", e.target.value)} aria-label="Visitantes por guía" /> visitantes.
                </p>
              </Fila>
              <Fila etiqueta="Horarios recomendados y estacionalidad:" error={errores.horario}>
                <p className="flex flex-wrap items-baseline gap-1">Franja horaria óptima:
                  <Linea type="time" value={f.hora_inicio} onChange={(e) => poner("hora_inicio", e.target.value)} aria-label="Inicio de la franja" /> a
                  <Linea type="time" value={f.hora_fin} onChange={(e) => poner("hora_fin", e.target.value)} aria-label="Fin de la franja" />
                  <span className="text-xs italic text-slate-500">(Ej. 06:00 a. m. – 09:30 a. m. para avistamiento de aves)</span>
                </p>
                <div className="flex flex-wrap items-center gap-4">Disponibilidad anual:
                  {o.temporadas.map((t) => <Marca key={t.codigo} checked={f.temporadas.includes(t.codigo)} onChange={(e) => alternarLista("temporadas", t.codigo, e.target.checked)}>{t.nombre}</Marca>)}
                </div>
              </Fila>
              <Fila etiqueta="Perfil del visitante y accesibilidad:">
                <div className="flex flex-wrap items-center gap-4">Público objetivo:
                  {o.publicos_objetivo.map((p) => <Marca key={p.codigo} checked={f.publicos.includes(p.codigo)} onChange={(e) => alternarLista("publicos", p.codigo, e.target.checked)}>{p.nombre}</Marca>)}
                </div>
                <p className="flex flex-wrap items-baseline gap-1">Edad mínima recomendada:
                  <Linea type="number" min={0} max={99} ancho="w-14" value={f.edad_minima} onChange={(e) => poner("edad_minima", e.target.value)} aria-label="Edad mínima" /> años
                </p>
                <Texto etiqueta="Restricciones médicas:" filas={2} value={f.restricciones_medicas} onChange={(e) => poner("restricciones_medicas", e.target.value)} />
                <Texto etiqueta="Condiciones de accesibilidad universal (movilidad reducida, sensorial):" filas={2} value={f.accesibilidad} onChange={(e) => poner("accesibilidad", e.target.value)} />
              </Fila>
            </Bloque>

            {/* ---------------- 3 ---------------- */}
            <Bloque titulo="3. Estructura vivencial e interpretación del patrimonio natural y cultural">
              <div className="border-b border-slate-300 p-3 text-sm">
                <p className="font-semibold text-slate-800">Relato central / Hilo conductor del recorrido (Tesis interpretativa):</p>
                <p className="mb-2 text-xs italic text-slate-500">¿Cuál es el mensaje clave de conservación y conexión emocional que el visitante se llevará al finalizar la experiencia en la Madrevieja Videles?</p>
                <Texto filas={3} value={f.relato_central} onChange={(e) => poner("relato_central", e.target.value)} aria-label="Relato central" />
              </div>
              <div className="overflow-x-auto p-3" data-error={errores.estaciones ? "si" : undefined}>
                {errores.estaciones && <p className="mb-2 text-sm font-medium text-red-600 print:hidden">{errores.estaciones}</p>}
                <table className="w-full min-w-[56rem] border-collapse text-xs">
                  <thead>
                    <tr className="bg-slate-100 text-left text-slate-800">
                      {["Estación / Hito", "Tiempo y Lugar", "Atractivo / Recurso Focal (Natural o Cultural)", "Tema del Guion y Técnica Interpretativa Vivencial", "PST Responsable y Apoyo Didáctico", ""].map((t) => (
                        <th key={t} className={`border border-slate-300 p-2 ${t ? "" : "w-8 print:hidden"}`}>{t}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {f.estaciones.map((x, i) => {
                      const ejemplo = EJEMPLOS[x.numero_orden] || [];
                      return (
                        <tr key={i} className="align-top">
                          <td className="w-40 space-y-1 border border-slate-300 p-2">
                            <span className="inline-flex items-baseline gap-1 font-semibold">Estación
                              <Linea type="number" min={0} ancho="w-10" value={x.numero_orden} onChange={(e) => ponerEstacion(i, "numero_orden", e.target.value)} aria-label="Número de estación" />
                            </span>
                            <Seleccion className="w-full" value={x.tipo} onChange={(e) => ponerEstacion(i, "tipo", e.target.value)} aria-label="Tipo de estación">
                              {o.tipos_estacion.map((t) => <option key={t.codigo} value={t.codigo}>{t.nombre}</option>)}
                            </Seleccion>
                            <Linea className="w-full" placeholder="[Nombre]" value={x.nombre} maxLength={150} onChange={(e) => ponerEstacion(i, "nombre", e.target.value)} aria-label="Nombre de la estación" />
                          </td>
                          <td className="w-36 space-y-1 border border-slate-300 p-2">
                            <span className="inline-flex items-baseline gap-1">Min
                              <Linea type="number" min={0} ancho="w-10" value={x.minuto_inicio} onChange={(e) => ponerEstacion(i, "minuto_inicio", e.target.value)} aria-label="Minuto inicial" />-
                              <Linea type="number" min={0} ancho="w-10" value={x.minuto_fin} onChange={(e) => ponerEstacion(i, "minuto_fin", e.target.value)} aria-label="Minuto final" />
                            </span>
                            <Linea className="w-full" placeholder="[Sector]" value={x.sector_lugar} maxLength={150} onChange={(e) => ponerEstacion(i, "sector_lugar", e.target.value)} aria-label="Sector o lugar" />
                          </td>
                          <td className="border border-slate-300 p-2">
                            <Texto filas={3} maximo={300} placeholder={ejemplo[0]} value={x.recurso_focal} onChange={(e) => ponerEstacion(i, "recurso_focal", e.target.value)} aria-label="Recurso focal" />
                          </td>
                          <td className="space-y-1 border border-slate-300 p-2">
                            <Texto filas={2} placeholder={ejemplo[1] || "Tema del guion"} value={x.tema_guion} onChange={(e) => ponerEstacion(i, "tema_guion", e.target.value)} aria-label="Tema del guion" />
                            <Texto filas={1} placeholder="Técnica interpretativa vivencial" value={x.tecnica_interpretativa} onChange={(e) => ponerEstacion(i, "tecnica_interpretativa", e.target.value)} aria-label="Técnica interpretativa" />
                          </td>
                          <td className="w-44 space-y-1 border border-slate-300 p-2">
                            <Seleccion className="w-full" value={x.prestador_responsable} onChange={(e) => ponerEstacion(i, "prestador_responsable", e.target.value)} aria-label="PST responsable">
                              <option value="">[PST / Guía]</option>
                              {o.prestadores.map((p) => <option key={p.id} value={p.id}>{p.nombre}</option>)}
                            </Seleccion>
                            <Linea className="w-full" placeholder={ejemplo[2] ? `[${ejemplo[2]}]` : "Apoyo didáctico"} value={x.apoyo_didactico} maxLength={250} onChange={(e) => ponerEstacion(i, "apoyo_didactico", e.target.value)} aria-label="Apoyo didáctico" />
                          </td>
                          <td className="border border-slate-300 p-1 text-center print:hidden">
                            <button type="button" className="text-slate-400 hover:text-red-600" onClick={() => poner("estaciones", f.estaciones.filter((_, j) => j !== i))} aria-label="Quitar estación">
                              <Trash2 className="size-4" />
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
                <button type="button" className="mt-2 inline-flex items-center gap-1 text-sm font-medium text-teal-700 hover:underline print:hidden"
                  onClick={() => poner("estaciones", [...f.estaciones, { ...ESTACIONES_FORMATO[1], numero_orden: Math.max(-1, ...f.estaciones.map((x) => Number(x.numero_orden))) + 1 }])}>
                  <Plus className="size-4" /> Agregar estación
                </button>
              </div>
            </Bloque>

            {/* ---------------- 4 ---------------- */}
            <Bloque titulo="4. Requerimientos logísticos, equipamiento y talento humano">
              <Fila etiqueta="Talento humano requerido:">
                <div className="grid gap-2 sm:grid-cols-2">
                  {o.perfiles_talento.map((p) => (
                    <div key={p.codigo} className="flex items-baseline gap-2">
                      <Marca checked={p.codigo in f.talento} onChange={(e) => alternar("talento", p.codigo, e.target.checked, 1)}>{p.nombre}</Marca>
                      {p.codigo in f.talento && <Linea type="number" min={1} max={50} ancho="w-12" value={f.talento[p.codigo]} onChange={(e) => ponerEn("talento", p.codigo, e.target.value)} aria-label={`Cantidad: ${p.nombre}`} />}
                    </div>
                  ))}
                </div>
                <p><b>Total personal:</b> {totalPersonal}</p>
              </Fila>
              <Fila etiqueta="Equipamiento suministrado por el PST:" error={errores.equipamiento}>
                <div className="grid gap-1 sm:grid-cols-3">
                  {o.equipamientos.map((x) => (
                    <Marca key={x.codigo} checked={x.codigo in f.equipamiento} onChange={(e) => alternar("equipamiento", x.codigo, e.target.checked)}>{x.codigo === "OTRO" ? "Otro:" : x.nombre}</Marca>
                  ))}
                </div>
                {"OTRO" in f.equipamiento && <Linea className="w-full" value={f.equipamiento.OTRO} maxLength={200} onChange={(e) => ponerEn("equipamiento", "OTRO", e.target.value)} aria-label="Otro equipamiento" />}
              </Fila>
              <Fila etiqueta="Indumentaria obligatoria del visitante:">
                <Texto filas={3} value={f.indumentaria} onChange={(e) => poner("indumentaria", e.target.value)} aria-label="Indumentaria" />
              </Fila>
              <Fila etiqueta="Servicios incluidos vs. No incluidos:" error={errores.servicios_incluidos}>
                <p className="font-medium">Incluye:</p>
                <div className="grid gap-1 sm:grid-cols-3">
                  {o.servicios_incluidos.map((s) => (
                    <Marca key={s.codigo} checked={s.codigo in f.servicios_incluidos} onChange={(e) => alternar("servicios_incluidos", s.codigo, e.target.checked)}>{s.codigo === "OTRO" ? "Otro:" : s.nombre}</Marca>
                  ))}
                </div>
                {"OTRO" in f.servicios_incluidos && <Linea className="w-full" value={f.servicios_incluidos.OTRO} maxLength={250} onChange={(e) => ponerEn("servicios_incluidos", "OTRO", e.target.value)} aria-label="Otro servicio incluido" />}
                <Texto etiqueta="No incluye:" filas={2} value={f.no_incluye} onChange={(e) => poner("no_incluye", e.target.value)} />
              </Fila>
            </Bloque>

            {/* ---------------- 5 ---------------- */}
            <Bloque titulo="5. Gestión del riesgo, seguridad operativa y sostenibilidad ambiental">
              <div className="overflow-x-auto p-3">
                <table className="w-full min-w-[48rem] border-collapse text-xs">
                  <thead>
                    <tr className="bg-slate-100 text-left text-slate-800">
                      {["Riesgo Identificado (Natural / Operativo / Médico)", "Nivel de Riesgo (Alto/Medio/Bajo)", "Medidas Preventivas (Antes y Durante el Recorrido)", "Protocolo de Reacción y Emergencia (Situación Inesperada)"].map((t) => (
                        <th key={t} className="border border-slate-300 p-2">{t}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {o.riesgos.map((r) => {
                      const valor = f.riesgos[r.codigo];
                      const elegir = (nivel) => ponerEn("riesgos", r.codigo, { medidas: r.medidas, protocolo: r.protocolo, ...valor, nivel });
                      return (
                        <tr key={r.codigo} className="align-top">
                          <td className="w-48 border border-slate-300 p-2"><b>{r.nombre}</b><span className="block text-slate-500">{r.categoria}</span></td>
                          <td className="w-32 border border-slate-300 p-2">
                            <div className="flex gap-2">
                              {o.niveles_riesgo.map((n) => (
                                <Opcion key={n.codigo} name={`riesgo-${r.codigo}`} checked={valor?.nivel === n.codigo} onChange={() => elegir(n.codigo)} title={n.nombre}>{LETRA_NIVEL[n.codigo] || n.nombre}</Opcion>
                              ))}
                            </div>
                            {valor && <button type="button" className="mt-1 text-[11px] text-slate-500 underline print:hidden" onClick={() => alternar("riesgos", r.codigo, false)}>No aplica</button>}
                          </td>
                          <td className="border border-slate-300 p-2">
                            {valor ? <Texto filas={3} value={valor.medidas} onChange={(e) => ponerEn("riesgos", r.codigo, { ...valor, medidas: e.target.value })} aria-label="Medidas preventivas" />
                              : <span className="text-slate-500">{r.medidas}</span>}
                          </td>
                          <td className="border border-slate-300 p-2">
                            {valor ? <Texto filas={3} value={valor.protocolo} onChange={(e) => ponerEn("riesgos", r.codigo, { ...valor, protocolo: e.target.value })} aria-label="Protocolo de reacción" />
                              : <span className="text-slate-500">{r.protocolo}</span>}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
                <p className="mt-1 text-xs text-slate-500 print:hidden">Marque A, M o B en cada riesgo que aplique; las medidas y protocolos sugeridos se pueden ajustar.</p>
              </div>
              <Fila etiqueta="Seguros y requisitos legales:">
                <div className="grid gap-1 sm:grid-cols-2">
                  {o.requisitos_legales.map((r) => <Marca key={r.codigo} checked={f.requisitos.includes(r.codigo)} onChange={(e) => alternarLista("requisitos", r.codigo, e.target.checked)}>{r.nombre}</Marca>)}
                </div>
              </Fila>
              <Fila etiqueta="Directorio de emergencia local:" error={errores.emergencias}>
                {o.tipos_entidad_emergencia.map((t) => {
                  const e = f.emergencias[t.codigo] || { nombre: "", telefono: "", tiempo_traslado: "" };
                  const cambiar = (campo, valor) => ponerEn("emergencias", t.codigo, { ...e, [campo]: valor });
                  const lista = `entidades-${t.codigo}`;
                  return (
                    <div key={t.codigo} className="flex flex-wrap items-baseline gap-2">
                      <Linea etiqueta={`${{ SALUD: "Centro de Salud / Hospital más cercano", BOMBEROS_DEFENSA_CIVIL: "Bomberos / Defensa Civil", POLICIA: "Policía de Turismo / Ambiental" }[t.codigo] || t.nombre}:`}
                        className="min-w-64 flex-1" list={lista} value={e.nombre} maxLength={150} onChange={(ev) => {
                          const existente = o.entidades_emergencia.find((x) => x.tipo === t.codigo && x.nombre === ev.target.value);
                          ponerEn("emergencias", t.codigo, { ...e, nombre: ev.target.value, telefono: existente?.telefono || e.telefono });
                        }} />
                      <datalist id={lista}>{o.entidades_emergencia.filter((x) => x.tipo === t.codigo).map((x) => <option key={x.id} value={x.nombre} />)}</datalist>
                      <Linea etiqueta="Tel:" inputMode="tel" ancho="w-32" value={e.telefono || ""} maxLength={20} onChange={(ev) => cambiar("telefono", ev.target.value)} />
                      {t.codigo === "SALUD" && (
                        <span className="inline-flex items-baseline gap-1">| Tiempo traslado:
                          <Linea type="number" min={0} ancho="w-14" value={e.tiempo_traslado ?? ""} onChange={(ev) => cambiar("tiempo_traslado", ev.target.value)} aria-label="Tiempo de traslado" /> min
                        </span>
                      )}
                    </div>
                  );
                })}
              </Fila>
              <Fila etiqueta="Criterios de Negocio Verde y Sostenibilidad (No dejar rastro):" error={errores.sostenibilidad}>
                <div className="grid gap-1 sm:grid-cols-2">
                  {o.criterios_sostenibilidad.map((c) => (
                    <Marca key={c.codigo} className={c.codigo === "APORTE_CONSERVACION" ? "sm:col-span-2" : ""} checked={c.codigo in f.sostenibilidad}
                      onChange={(e) => alternar("sostenibilidad", c.codigo, e.target.checked)}>{c.nombre}{c.codigo === "APORTE_CONSERVACION" ? ":" : ""}</Marca>
                  ))}
                </div>
                {"APORTE_CONSERVACION" in f.sostenibilidad && (
                  <Linea className="w-full" placeholder="¿Cómo contribuye? Ej. 5 % de cada reserva para siembra de árboles nativos" value={f.sostenibilidad.APORTE_CONSERVACION} maxLength={300}
                    onChange={(e) => ponerEn("sostenibilidad", "APORTE_CONSERVACION", e.target.value)} aria-label="Contribución a la conservación" />
                )}
              </Fila>
            </Bloque>

            {/* ---------------- 6 ---------------- */}
            <Bloque titulo="6. Estructura de costos, tarifas y validación del producto">
              <Fila etiqueta="Tarifa referencial por persona (COP):" requerido error={errores.tarifas_persona}>
                <TablaTarifas filas={f.tarifas_persona} onCambiar={(filas) => poner("tarifas_persona", filas)} />
                <p className="flex flex-wrap items-baseline gap-1 pt-2">Tarifa neta operador / agencia: $
                  <Linea type="number" min={0} step={1000} ancho="w-32" value={f.tarifa_neta} onChange={(e) => poner("tarifa_neta", e.target.value)} aria-label="Tarifa neta" />
                  | Comisión aliados (si aplica):
                  <Linea type="number" min={0} max={100} ancho="w-16" value={f.comision_aliados} onChange={(e) => poner("comision_aliados", e.target.value)} aria-label="Comisión de aliados" /> %
                </p>
              </Fila>
              <Fila etiqueta="Políticas de reserva y cancelación:" error={errores.condiciones}>
                <p className="flex flex-wrap items-baseline gap-1">Anticipo requerido:
                  <Linea type="number" min={0} max={100} ancho="w-16" value={f.porcentaje_anticipo} onChange={(e) => poner("porcentaje_anticipo", e.target.value)} aria-label="Porcentaje de anticipo" /> % con
                  <Linea type="number" min={0} max={365} ancho="w-14" value={f.dias_anticipacion} onChange={(e) => poner("dias_anticipacion", e.target.value)} aria-label="Días de antelación" /> días de antelación.
                </p>
                <div className="flex flex-wrap items-center gap-4">Reprogramación por fuerza mayor climática:
                  <Opcion name="reprogramacion" checked={f.reprogramacion_clima === true} onChange={() => poner("reprogramacion_clima", true)}>Sí</Opcion>
                  <Opcion name="reprogramacion" checked={f.reprogramacion_clima === false} onChange={() => poner("reprogramacion_clima", false)}>No</Opcion>
                </div>
              </Fila>
              <Fila etiqueta="Lista de chequeo de alistamiento (Productos del taller):">
                <div className="grid gap-1 sm:grid-cols-2">
                  {o.items_alistamiento.map((i) => <Marca key={i.codigo} checked={f.alistamiento.includes(i.codigo)} onChange={(e) => alternarLista("alistamiento", i.codigo, e.target.checked)}>{i.nombre}</Marca>)}
                </div>
              </Fila>
              <Fila etiqueta="Responsable de elaboración y validación:" requerido error={errores.elaborado_por}>
                <div className="flex flex-wrap items-baseline gap-4">
                  <Linea etiqueta="Elaborado por (PST):" className="min-w-64 flex-1" value={f.elaborado_por} maxLength={150} onChange={(e) => poner("elaborado_por", e.target.value)} />
                  <span><b>Validado por (Facilitador / OGD):</b>{" "}
                    {documento.datos?.diligenciamiento?.validado_por || <span className="text-slate-500">pendiente (se registra con la acción «Validar»)</span>}
                  </span>
                </div>
              </Fila>
            </Bloque>
          </article>
        </div>
      )}
    </EstadoCarga>
  );
}
