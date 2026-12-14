import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";

import api, { erroresDeCampos, mensajeError } from "../../../../api/cliente";
import { Alerta, EstadoCarga } from "../../../../components/ui";
import { useApi } from "../../../../hooks/useApi";
import { hoyISO } from "../../../../utils/formato";
import { BarraFormulario, EstadoDiligenciamiento, ResumenErrores, nombreCorto, num, vacio } from "./comun";
import {
  Bloque, EncabezadoDocumento, Fila, Instrucciones, Linea, Marca, Opcion, Seleccion, TablaTarifas, TARIFAS_FORMATO, Texto,
  errorTarifas, horaCorta, irAlPrimerError,
} from "./Documento";

const RUTA = "/panel/turismo/formularios/portafolio";
const RESPALDOS_CON_NUMERO = ["RNT", "CAMARA_COMERCIO", "TARJETA_GUIA"];

const VACIO = {
  prestador_id: null, recorrido_id: null, numero_registro: "", nombre_comercial: "", representante_nombre: "",
  representante_documento: "", cargo_representante: "", respaldos: {}, canales: {}, municipio: "", corregimiento: "",
  vereda: "", historia: "", propuesta_valor: "", recorrido_nombre: "", eslogan: "", modalidad: "INDIVIDUAL",
  aliados: [], descripcion: "", momentos: ["", "", ""], horas: "", minutos: "", nivel_dificultad: "", hora_inicio: "",
  hora_fin: "", grupo_min: "", grupo_max: "", punto_encuentro: "", servicios_incluidos: {}, no_incluye: "",
  recomendaciones: "", tarifas_persona: TARIFAS_FORMATO, tarifa_grupo_especial: "", grupo_especial_desde: "",
  porcentaje_anticipo: "", dias_anticipacion: "", politica_reserva: "", ofertas: {}, articulacion: "",
  tiene_logo: false, colores_marca: "", fotos: {}, autoriza_imagen: false, acepta_declaracion: false,
  firmante_nombre: "", fecha: hoyISO(),
};

/** Documento de la API -> estado del formulario (sin null en los campos de texto). */
function desdeApi(datos) {
  const f = { ...VACIO };
  for (const [clave, valor] of Object.entries(datos || {})) if (valor !== null && valor !== undefined && clave in f) f[clave] = valor;
  const momentos = [...(datos.momentos || [])];
  while (momentos.length < 3) momentos.push("");
  f.momentos = momentos;
  if (datos.duracion_minutos) {
    f.horas = Math.floor(datos.duracion_minutos / 60);
    f.minutos = datos.duracion_minutos % 60;
  }
  f.hora_inicio = horaCorta(datos.hora_inicio);
  f.hora_fin = horaCorta(datos.hora_fin);
  f.tarifas_persona = datos.tarifas_persona?.length
    ? datos.tarifas_persona.map((t) => ({ desde: t.desde, hasta: t.hasta, valor: num(t.valor) }))
    : TARIFAS_FORMATO;
  if (!f.firmante_nombre) f.firmante_nombre = f.representante_nombre;
  f.acepta_declaracion = datos.diligenciamiento?.acepta_declaracion || false;
  return f;
}

/** Mismas reglas que el backend, para avisar antes de enviar. */
function validar(f) {
  const e = {};
  if (vacio(f.nombre_comercial)) e.nombre_comercial = "Escriba el nombre comercial del emprendimiento.";
  if (vacio(f.representante_nombre)) e.representante_nombre = "Escriba el nombre del representante o contacto.";
  else if (!vacio(f.representante_documento) && !/^\d{5,15}$/.test(f.representante_documento)) e.representante_nombre = "La cédula solo admite números (5 a 15 dígitos).";
  const respaldoSinNumero = Object.entries(f.respaldos).some(([c, r]) => r.marcado && RESPALDOS_CON_NUMERO.includes(c) && vacio(r.identificador));
  if (respaldoSinNumero) e.respaldos = "Escriba el número de cada respaldo marcado (RNT, Cámara de Comercio, Tarjeta Guía).";
  const c = f.canales;
  if (vacio(c.WHATSAPP) && vacio(c.TELEFONO) && vacio(c.CORREO)) e.canales = "Indique al menos un WhatsApp, teléfono o correo para reservas.";
  else if ([c.WHATSAPP, c.TELEFONO].some((t) => !vacio(t) && !/^\+?[\d ]{7,20}$/.test(t))) e.canales = "El WhatsApp y el teléfono solo admiten números (y + al inicio).";
  else if (!vacio(c.CORREO) && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(c.CORREO)) e.canales = "Correo electrónico no válido.";
  if (vacio(f.municipio)) e.municipio = "Seleccione el municipio.";
  if (vacio(f.recorrido_nombre)) e.recorrido_nombre = "Escriba el nombre comercial del recorrido.";
  if (f.modalidad === "ARTICULADO" && !f.aliados.length) e.aliados = "Marque al menos un PST aliado para la experiencia conjunta.";
  if (!f.momentos.some((m) => !vacio(m))) e.momentos = "Describa al menos un momento imperdible.";
  const duracion = Number(f.horas || 0) * 60 + Number(f.minutos || 0);
  if ((f.horas !== "" || f.minutos !== "") && (duracion < 1 || Number(f.minutos || 0) > 59)) e.duracion = "Duración no válida (minutos de 0 a 59).";
  if (!vacio(f.grupo_min) && !vacio(f.grupo_max) && Number(f.grupo_max) < Number(f.grupo_min)) e.grupo = "El máximo de personas debe ser mayor o igual que el mínimo.";
  if (f.hora_inicio && f.hora_fin && f.hora_fin <= f.hora_inicio) e.horario = "La hora final debe ser posterior a la de inicio.";
  if ("OTRO" in f.servicios_incluidos && vacio(f.servicios_incluidos.OTRO)) e.servicios_incluidos = "Especifique el «Otro» servicio incluido.";
  const tarifas = errorTarifas(f.tarifas_persona);
  if (tarifas) e.tarifas_persona = tarifas;
  if (!vacio(f.grupo_especial_desde) && vacio(f.tarifa_grupo_especial)) e.tarifa_grupo_especial = "Indique la tarifa especial para grupos.";
  if (!vacio(f.porcentaje_anticipo) && (f.porcentaje_anticipo < 0 || f.porcentaje_anticipo > 100)) e.porcentaje_anticipo = "El anticipo va de 0 a 100 %.";
  const totalFotos = Object.values(f.fotos).reduce((a, b) => a + Number(b || 0), 0);
  if (totalFotos > 0 && !f.autoriza_imagen) e.autoriza_imagen = "Para usar las fotos en el portafolio se necesita la autorización de uso de imagen.";
  if (f.acepta_declaracion && vacio(f.firmante_nombre)) e.firmante_nombre = "Escriba el nombre de quien firma.";
  return e;
}

/** Estado del formulario -> datos para la API. */
function aApi(f) {
  const duracion = Number(f.horas || 0) * 60 + Number(f.minutos || 0);
  return {
    ...f,
    fecha: f.fecha || undefined,
    municipio: num(f.municipio), corregimiento: num(f.corregimiento), vereda: num(f.vereda),
    duracion_minutos: duracion || null, nivel_dificultad: f.nivel_dificultad || null,
    hora_inicio: f.hora_inicio || null, hora_fin: f.hora_fin || null,
    grupo_min: num(f.grupo_min), grupo_max: num(f.grupo_max),
    tarifa_grupo_especial: num(f.tarifa_grupo_especial), grupo_especial_desde: num(f.grupo_especial_desde),
    porcentaje_anticipo: num(f.porcentaje_anticipo), dias_anticipacion: num(f.dias_anticipacion),
    aliados: f.modalidad === "ARTICULADO" ? f.aliados : [],
    fotos: Object.fromEntries(Object.entries(f.fotos).map(([k, v]) => [k, Number(v || 0)])),
  };
}

/** Errores de la API (claves del backend) -> claves de las filas del formulario. */
const FILA_DE = { duracion_minutos: "duracion", grupo_max: "grupo", grupo_min: "grupo", hora_fin: "horario", hora_inicio: "horario", corregimiento: "municipio", vereda: "municipio" };

/** FRM-POR-MV-02: Formulario de recolección de información para el portafolio de servicios. */
export default function FormularioPortafolio() {
  const [busqueda] = useSearchParams();
  const navegar = useNavigate();
  const recorridoId = busqueda.get("recorrido");
  const prestadorId = busqueda.get("prestador");
  const opciones = useApi("/turismo/formularios/opciones/");
  const parametros = recorridoId ? { recorrido: recorridoId } : prestadorId ? { prestador: prestadorId } : {};
  const documento = useApi("/turismo/formularios/portafolio/", parametros);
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
  const alternar = (grupo, clave, marcado, valor = "") => setF((a) => {
    const copia = { ...a[grupo] };
    if (marcado) copia[clave] = copia[clave] ?? valor;
    else delete copia[clave];
    return { ...a, [grupo]: copia };
  });

  const corregimientos = useMemo(() => (o?.corregimientos || []).filter((c) => String(c.municipio_id) === String(f.municipio)), [o, f.municipio]);
  const veredas = useMemo(() => (o?.veredas || []).filter((v) => String(v.municipio_id) === String(f.municipio)
    && (!f.corregimiento || !v.corregimiento_id || String(v.corregimiento_id) === String(f.corregimiento))), [o, f.municipio, f.corregimiento]);
  const posiblesAliados = (o?.prestadores || []).filter((p) => p.id !== f.prestador_id);
  const totalFotos = Object.values(f.fotos).reduce((a, b) => a + Number(b || 0), 0);

  async function guardar() {
    setExito("");
    setGeneral("");
    const encontrados = validar(f);
    setErrores(encontrados);
    if (Object.keys(encontrados).length) return irAlPrimerError();
    setGuardando(true);
    try {
      const { data } = await api.post("/turismo/formularios/portafolio/", aApi(f));
      setExito(data.estado === "DILIGENCIADO"
        ? "Formulario guardado y firmado (diligenciado). Ya puede pasar a validación."
        : "Borrador guardado. Para enviarlo, marque la declaración de veracidad del punto 20 y guarde de nuevo.");
      if (String(data.recorrido_id) !== String(recorridoId)) navegar(`${RUTA}?recorrido=${data.recorrido_id}`, { replace: true });
      else documento.recargar();
      opciones.recargar();
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (error) {
      const deCampos = erroresDeCampos(error);
      const porFila = {};
      for (const [clave, mensaje] of Object.entries(deCampos)) porFila[FILA_DE[clave] || clave.split(".")[0]] = mensaje;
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
        <div className="mx-auto max-w-5xl">
          <BarraFormulario ruta={RUTA} recorridos={o.recorridos} recorridoId={recorridoId} guardando={guardando} onGuardar={guardar} />
          {exito && <Alerta tipo="exito" className="mb-4 print:hidden">{exito}{" "}
            {f.recorrido_id && <Link className="font-semibold underline" to={`/panel/turismo/formularios/ficha-tecnica?recorrido=${f.recorrido_id}`}>Continuar con la ficha técnica →</Link>}
          </Alerta>}
          <ResumenErrores errores={errores} general={general} />
          <EstadoDiligenciamiento diligenciamiento={documento.datos?.diligenciamiento} recorridoId={f.recorrido_id} />

          <article className="bg-white p-4 shadow-sm ring-1 ring-slate-200 sm:p-8 print:p-0 print:shadow-none print:ring-0">
            <EncabezadoDocumento
              titulo="Formulario de recolección de información para diseño de portafolio de recorridos turísticos"
              subtitulo="Portafolio de experiencias y servicios PST · Herramienta de captura comercial, narrativa y visual para Prestadores de Servicios Turísticos (PST) comunitarios y redes de negocios verdes"
              codigo="FRM-POR-MV-02" version="1.0 - 2026"
              extra={<label className="block"><b>N.º de Registro PST:</b><Linea value={f.numero_registro} maxLength={30} onChange={(e) => poner("numero_registro", e.target.value)} /></label>}
            />
            <Instrucciones titulo="Instrucciones para el Prestador de Servicios Turísticos (PST):">
              Este formulario permite recopilar toda la información estratégica, comercial y emocional necesaria para redactar y diagramar su
              Portafolio de Servicios Turísticos (ya sea de forma individual o en alianza con otros prestadores). Responda con lenguaje claro,
              cercano y auténtico, destacando aquello que hace única su experiencia en la Madrevieja Videles y el Valle del Cauca.
            </Instrucciones>

            {/* ---------------- BLOQUE A ---------------- */}
            <Bloque titulo="Bloque A. Identidad del prestador de servicios turísticos (PST) y propuesta de valor">
              <Fila numero={1} etiqueta="Nombre comercial del emprendimiento / PST:" requerido error={errores.nombre_comercial}>
                <Linea value={f.nombre_comercial} maxLength={150} onChange={(e) => poner("nombre_comercial", e.target.value)} aria-label="Nombre comercial" />
              </Fila>
              <Fila numero={2} etiqueta="Nombre del representante o contacto principal y cargo:" requerido error={errores.representante_nombre}>
                <div className="grid gap-2 sm:grid-cols-3">
                  <Linea etiqueta="Nombre:" className="sm:col-span-2" value={f.representante_nombre} maxLength={150} onChange={(e) => poner("representante_nombre", e.target.value)} />
                  <Linea etiqueta="C.C.:" inputMode="numeric" placeholder="opcional" value={f.representante_documento} maxLength={15} onChange={(e) => poner("representante_documento", e.target.value.replace(/\D/g, ""))} />
                </div>
                <Linea etiqueta="Cargo:" className="w-full" value={f.cargo_representante} maxLength={100} onChange={(e) => poner("cargo_representante", e.target.value)} />
              </Fila>
              <Fila numero={3} etiqueta="Formalización y respaldos actuales:" error={errores.respaldos}>
                <div className="grid gap-2">
                  {o.tipos_respaldo.map((t) => {
                    const r = f.respaldos[t.codigo] || { marcado: false, identificador: "" };
                    const etiqueta = { RNT: "RNT N.º:", ASOCIACION_RED: "Asociación / Red comunitaria a la que pertenece:" }[t.codigo] || `${t.nombre}:`;
                    return (
                      <div key={t.codigo} className="flex flex-wrap items-baseline gap-2">
                        <Marca checked={r.marcado} onChange={(e) => ponerEn("respaldos", t.codigo, {
                          marcado: e.target.checked,
                          identificador: r.identificador || (t.codigo === "RNT" ? f.numero_registro : ""),
                        })}>{etiqueta}</Marca>
                        <Linea className="min-w-48 flex-1" value={r.identificador} maxLength={150} disabled={!r.marcado} aria-label={`Número de ${t.nombre}`}
                          onChange={(e) => ponerEn("respaldos", t.codigo, { ...r, identificador: e.target.value })} />
                      </div>
                    );
                  })}
                </div>
              </Fila>
              <Fila numero={4} etiqueta="Canales de contacto y reservas para el portafolio:" requerido error={errores.canales || errores.municipio}>
                <div className="grid gap-2 sm:grid-cols-2">
                  <Linea etiqueta="WhatsApp:" inputMode="tel" value={f.canales.WHATSAPP || ""} maxLength={20} onChange={(e) => ponerEn("canales", "WHATSAPP", e.target.value)} />
                  <Linea etiqueta="Teléfono:" inputMode="tel" value={f.canales.TELEFONO || ""} maxLength={20} onChange={(e) => ponerEn("canales", "TELEFONO", e.target.value)} />
                  <Linea etiqueta="Correo electrónico:" type="email" className="sm:col-span-2" value={f.canales.CORREO || ""} maxLength={200} onChange={(e) => ponerEn("canales", "CORREO", e.target.value)} />
                  <Linea etiqueta="Instagram:" value={f.canales.INSTAGRAM || ""} maxLength={200} onChange={(e) => ponerEn("canales", "INSTAGRAM", e.target.value)} />
                  <Linea etiqueta="Facebook:" value={f.canales.FACEBOOK || ""} maxLength={200} onChange={(e) => ponerEn("canales", "FACEBOOK", e.target.value)} />
                  <Linea etiqueta="Web:" className="sm:col-span-2" value={f.canales.SITIO_WEB || ""} maxLength={200} onChange={(e) => ponerEn("canales", "SITIO_WEB", e.target.value)} />
                </div>
                <p className="pt-2 font-medium text-slate-700">Ubicación (Vereda / Corregimiento / Municipio):</p>
                <div className="flex flex-wrap gap-3">
                  <Seleccion value={f.vereda || ""} onChange={(e) => poner("vereda", e.target.value)} disabled={!f.municipio} aria-label="Vereda">
                    <option value="">Vereda…</option>
                    {veredas.map((v) => <option key={v.id} value={v.id}>{v.nombre}</option>)}
                  </Seleccion>
                  <Seleccion value={f.corregimiento || ""} onChange={(e) => setF((a) => ({ ...a, corregimiento: e.target.value, vereda: "" }))} disabled={!f.municipio} aria-label="Corregimiento">
                    <option value="">Corregimiento…</option>
                    {corregimientos.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
                  </Seleccion>
                  <Seleccion value={f.municipio || ""} onChange={(e) => setF((a) => ({ ...a, municipio: e.target.value, corregimiento: "", vereda: "" }))} aria-label="Municipio">
                    <option value="">Municipio (Valle del Cauca)…</option>
                    {o.municipios.map((m) => <option key={m.id} value={m.id}>{m.nombre}</option>)}
                  </Seleccion>
                </div>
              </Fila>
              <Fila numero={5} etiqueta="Historia y esencia del emprendimiento (Storytelling):"
                ayuda="¿Quiénes son, cómo nació esta iniciativa y cuál es su vínculo con la conservación de la Madrevieja Videles? (Máx. 4 líneas)">
                <Texto filas={4} maximo={600} value={f.historia} onChange={(e) => poner("historia", e.target.value)} aria-label="Historia" />
              </Fila>
              <Fila numero={6} etiqueta="Sello diferencial / Propuesta de valor verde:"
                ayuda="¿Qué hace especial su servicio frente a otros? (Ej. guianza local experta, cocina tradicional con productos de la huerta, aporte a la restauración del humedal, atención personalizada)">
                <Texto filas={3} value={f.propuesta_valor} onChange={(e) => poner("propuesta_valor", e.target.value)} aria-label="Propuesta de valor" />
              </Fila>
            </Bloque>

            {/* ---------------- BLOQUE B ---------------- */}
            <Bloque titulo="Bloque B. Información comercial de los recorridos y experiencias (para catálogo)"
              nota="Diligencie un bloque por cada recorrido individual o recorrido temático conjunto que desee promocionar en el portafolio (guarde y use «Nuevo» para el siguiente).">
              <Fila numero={7} etiqueta="Nombre comercial del recorrido:" requerido error={errores.recorrido_nombre}>
                <Linea value={f.recorrido_nombre} maxLength={150} onChange={(e) => poner("recorrido_nombre", e.target.value)} aria-label="Nombre del recorrido" />
              </Fila>
              <Fila numero={8} etiqueta="Frase gancho o eslogan comercial (1 línea):" error={errores.eslogan}>
                <Linea value={f.eslogan} maxLength={250} placeholder="Ej. «Navega el espejo de agua de la Madrevieja Videles al amanecer entre garzas y memoria viva»" onChange={(e) => poner("eslogan", e.target.value)} aria-label="Eslogan" />
              </Fila>
              <Fila numero={9} etiqueta="Tipo de experiencia:" error={errores.aliados}>
                <div className="flex flex-wrap gap-4">
                  <Opcion name="modalidad" checked={f.modalidad === "INDIVIDUAL"} onChange={() => poner("modalidad", "INDIVIDUAL")}>Individual del PST</Opcion>
                  <Opcion name="modalidad" checked={f.modalidad === "ARTICULADO"} onChange={() => poner("modalidad", "ARTICULADO")}>Experiencia conjunta en red</Opcion>
                </div>
                {f.modalidad === "ARTICULADO" && (
                  <div>
                    <p className="font-medium text-slate-700">PST aliados:</p>
                    <div className="mt-1 grid gap-1 sm:grid-cols-2">
                      {posiblesAliados.map((p) => (
                        <Marca key={p.id} checked={f.aliados.includes(p.id)}
                          onChange={(e) => poner("aliados", e.target.checked ? [...f.aliados, p.id] : f.aliados.filter((x) => x !== p.id))}>
                          {p.nombre} <span className="text-xs text-slate-500">({p.municipio})</span>
                        </Marca>
                      ))}
                    </div>
                    {!posiblesAliados.length && <p className="text-slate-500">No hay otros prestadores registrados. Regístrelos primero con este mismo formulario.</p>}
                  </div>
                )}
              </Fila>
              <Fila numero={10} etiqueta="Descripción atractiva de la experiencia (¿Qué vivirá el turista?):"
                ayuda="Redacte en lenguaje inspirador el paso a paso de lo que el visitante verá, sentirá, aprenderá y probará.">
                <Texto filas={5} value={f.descripcion} onChange={(e) => poner("descripcion", e.target.value)} aria-label="Descripción" />
              </Fila>
              <Fila numero={11} etiqueta="Lo más destacado (3 momentos imperdibles):" requerido error={errores.momentos}>
                {f.momentos.map((m, i) => (
                  <Linea key={i} etiqueta={`• Momento ${i + 1}:`} className="w-full" value={m} maxLength={300}
                    onChange={(e) => poner("momentos", f.momentos.map((x, j) => (j === i ? e.target.value : x)))} />
                ))}
              </Fila>
              <Fila numero={12} etiqueta="Ficha rápida para el cliente:" error={errores.duracion || errores.grupo || errores.horario}>
                <div className="flex flex-wrap items-baseline gap-x-6 gap-y-2">
                  <span className="inline-flex items-baseline gap-1"><b>• Duración:</b>
                    <Linea type="number" min={0} max={24} ancho="w-12" value={f.horas} onChange={(e) => poner("horas", e.target.value)} aria-label="Horas" /> h
                    <Linea type="number" min={0} max={59} ancho="w-12" value={f.minutos} onChange={(e) => poner("minutos", e.target.value)} aria-label="Minutos" /> min
                  </span>
                  <span className="inline-flex flex-wrap items-center gap-3"><b>• Nivel de dificultad:</b>
                    {o.niveles_dificultad.map((n) => (
                      <Opcion key={n.codigo} name="dificultad" checked={f.nivel_dificultad === n.codigo} onChange={() => poner("nivel_dificultad", n.codigo)}>{nombreCorto(n.nombre)}</Opcion>
                    ))}
                  </span>
                  <span className="inline-flex items-baseline gap-1"><b>• Horario sugerido:</b>
                    <Linea type="time" value={f.hora_inicio} onChange={(e) => poner("hora_inicio", e.target.value)} aria-label="Hora de inicio" /> a
                    <Linea type="time" value={f.hora_fin} onChange={(e) => poner("hora_fin", e.target.value)} aria-label="Hora de fin" />
                  </span>
                  <span className="inline-flex items-baseline gap-1"><b>• Tamaño de grupo:</b> Mín.
                    <Linea type="number" min={1} ancho="w-14" value={f.grupo_min} onChange={(e) => poner("grupo_min", e.target.value)} aria-label="Mínimo de personas" /> / Máx.
                    <Linea type="number" min={1} ancho="w-14" value={f.grupo_max} onChange={(e) => poner("grupo_max", e.target.value)} aria-label="Máximo de personas" /> personas
                  </span>
                </div>
                <Linea etiqueta="• Punto de encuentro:" className="w-full" value={f.punto_encuentro} maxLength={250} onChange={(e) => poner("punto_encuentro", e.target.value)} />
              </Fila>
              <Fila numero={13} etiqueta="¿Qué incluye el plan?" error={errores.servicios_incluidos}>
                <div className="grid gap-1 sm:grid-cols-3">
                  {o.servicios_incluidos.map((s) => (
                    <Marca key={s.codigo} className={s.codigo === "OTRO" ? "sm:col-span-3" : ""} checked={s.codigo in f.servicios_incluidos}
                      onChange={(e) => alternar("servicios_incluidos", s.codigo, e.target.checked)}>
                      {s.codigo === "OTRO" ? "Otro:" : s.nombre}
                    </Marca>
                  ))}
                </div>
                {"OTRO" in f.servicios_incluidos && (
                  <Linea className="w-full" placeholder="¿Cuál?" value={f.servicios_incluidos.OTRO} maxLength={250} onChange={(e) => ponerEn("servicios_incluidos", "OTRO", e.target.value)} aria-label="Otro servicio incluido" />
                )}
              </Fila>
              <Fila numero={14} etiqueta="¿Qué NO incluye y qué debe llevar el visitante?">
                <Texto etiqueta="No incluye:" filas={2} value={f.no_incluye} onChange={(e) => poner("no_incluye", e.target.value)} />
                <Texto etiqueta="Recomendaciones al turista:" filas={2} value={f.recomendaciones} onChange={(e) => poner("recomendaciones", e.target.value)} />
              </Fila>
              <Fila numero={15} etiqueta="Tarifas comerciales y condiciones:" requerido error={errores.tarifas_persona || errores.tarifa_grupo_especial || errores.porcentaje_anticipo}>
                <p className="font-medium text-slate-700">Tarifa por persona (según tamaño de grupo):</p>
                <TablaTarifas filas={f.tarifas_persona} onCambiar={(filas) => poner("tarifas_persona", filas)} />
                <p className="flex flex-wrap items-baseline gap-1 pt-2"><b>Tarifa especial grupos / colegios / agencias:</b> $
                  <Linea type="number" min={0} step={1000} ancho="w-32" value={f.tarifa_grupo_especial} onChange={(e) => poner("tarifa_grupo_especial", e.target.value)} aria-label="Tarifa especial por persona" />
                  por persona, desde
                  <Linea type="number" min={1} ancho="w-14" value={f.grupo_especial_desde} onChange={(e) => poner("grupo_especial_desde", e.target.value)} aria-label="Desde cuántas personas" /> personas
                </p>
                <p className="flex flex-wrap items-baseline gap-1 pt-2"><b>Política de reserva (anticipo y días previos):</b>
                  <Linea type="number" min={0} max={100} ancho="w-16" value={f.porcentaje_anticipo} onChange={(e) => poner("porcentaje_anticipo", e.target.value)} aria-label="Porcentaje de anticipo" /> % de anticipo con
                  <Linea type="number" min={0} max={365} ancho="w-14" value={f.dias_anticipacion} onChange={(e) => poner("dias_anticipacion", e.target.value)} aria-label="Días de antelación" /> días de antelación.
                </p>
                <Texto filas={2} placeholder="Condiciones de cancelación y reprogramación…" value={f.politica_reserva} onChange={(e) => poner("politica_reserva", e.target.value)} aria-label="Política de reserva" />
              </Fila>
            </Bloque>

            {/* ---------------- BLOQUE C ---------------- */}
            <Bloque titulo="Bloque C. Servicios complementarios y articulación en ruta">
              <Fila numero={16} etiqueta="Otros servicios disponibles para empaquetar:">
                <div className="grid gap-1 sm:grid-cols-2">
                  {o.servicios_complementarios.map((s) => (
                    <Marca key={s.codigo} checked={s.codigo in f.ofertas} onChange={(e) => alternar("ofertas", s.codigo, e.target.checked)}>{s.nombre}</Marca>
                  ))}
                </div>
              </Fila>
              <Fila numero={17} etiqueta="Disponibilidad para operar en recorridos temáticos conjuntos:"
                ayuda="¿Con cuáles otros prestadores o servicios del territorio puede articular este recorrido para ofrecer un paquete de día completo o pasadía?">
                <Texto filas={3} maximo={300} value={f.articulacion} onChange={(e) => poner("articulacion", e.target.value)} aria-label="Articulación" />
              </Fila>
            </Bloque>

            {/* ---------------- BLOQUE D ---------------- */}
            <Bloque titulo="Bloque D. Insumos visuales, logotipo y validación para diagramación">
              <Fila numero={18} etiqueta="Identidad visual existente:">
                <div className="flex flex-wrap items-center gap-4">
                  <span>¿Cuenta con logotipo en alta resolución (PNG/PDF/Vector)?</span>
                  <Opcion name="logo" checked={f.tiene_logo} onChange={() => poner("tiene_logo", true)}>Sí</Opcion>
                  <Opcion name="logo" checked={!f.tiene_logo} onChange={() => poner("tiene_logo", false)}>No (requiere apoyo de diseño)</Opcion>
                </div>
                <Linea etiqueta="Colores o elementos representativos de su marca:" className="w-full" value={f.colores_marca} maxLength={200} onChange={(e) => poner("colores_marca", e.target.value)} />
              </Fila>
              <Fila numero={19} etiqueta="Banco fotográfico entregado:" error={errores.autoriza_imagen}>
                <div className="grid gap-2 sm:grid-cols-2">
                  {o.tipos_foto.map((t) => (
                    <div key={t.codigo} className="flex items-baseline gap-2">
                      <Marca checked={t.codigo in f.fotos} onChange={(e) => alternar("fotos", t.codigo, e.target.checked, 1)}>{t.nombre.replace("Paisaje / ecosistema", "Foto del paisaje / ecosistema")}</Marca>
                      {t.codigo in f.fotos && (
                        <Linea type="number" min={0} max={1000} ancho="w-14" value={f.fotos[t.codigo]} onChange={(e) => ponerEn("fotos", t.codigo, e.target.value)} aria-label={`Cantidad: ${t.nombre}`} />
                      )}
                    </div>
                  ))}
                </div>
                <div className="flex flex-wrap items-center gap-4 pt-1">
                  <span><b>Cantidad de fotos entregadas:</b> {totalFotos}</span>
                  <span className="text-slate-400">|</span>
                  <span>¿Cuenta con autorización de uso de imagen?</span>
                  <Opcion name="imagen" checked={f.autoriza_imagen} onChange={() => poner("autoriza_imagen", true)}>Sí</Opcion>
                  <Opcion name="imagen" checked={!f.autoriza_imagen} onChange={() => poner("autoriza_imagen", false)}>No</Opcion>
                </div>
              </Fila>
              <Fila numero={20} etiqueta="Compromiso de calidad y veracidad:" error={errores.firmante_nombre}>
                <Marca checked={f.acepta_declaracion} onChange={(e) => poner("acepta_declaracion", e.target.checked)}>
                  Declaro que la información suministrada es verídica, corresponde a servicios estandarizados bajo criterios de seguridad e
                  interpretación ambiental, y autorizo su inclusión en el portafolio turístico.
                </Marca>
                <div className="flex flex-wrap gap-4">
                  <Linea etiqueta="Firma PST:" className="min-w-64 flex-1" placeholder="Nombre de quien firma" value={f.firmante_nombre} maxLength={150} onChange={(e) => poner("firmante_nombre", e.target.value)} />
                  <Linea etiqueta="Fecha:" type="date" value={f.fecha} max={hoyISO()} onChange={(e) => poner("fecha", e.target.value)} />
                </div>
                <p className="text-xs text-slate-500 print:hidden">Sin la declaración, el formulario se guarda como borrador. Con ella queda «diligenciado» y listo para validar.</p>
              </Fila>
            </Bloque>
          </article>
        </div>
      )}
    </EstadoCarga>
  );
}
