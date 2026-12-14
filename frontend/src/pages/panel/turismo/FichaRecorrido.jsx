import { ArrowLeft, CheckCircle2, CircleAlert, ClipboardList, ExternalLink, FileText, Pencil } from "lucide-react";
import { useState } from "react";
import { Link, useParams } from "react-router";

import api, { mensajeError } from "../../../api/cliente";
import { Alerta, Boton, EstadoCarga, Insignia, Modal, Tarjeta } from "../../../components/ui";
import { useApi } from "../../../hooks/useApi";
import FormularioRecurso from "../FormularioRecurso";
import { ESTADOS_RECORRIDO, FICHAS_RECORRIDO, PARTES_RECORRIDO, RELACIONES_RECORRIDO } from "./config";
import EditorRelacion from "./EditorRelacion";

const PESTANAS = [
  ["ficha", "Ficha básica"],
  ["guion", "Guion y tarifas"],
  ["producto", "Producto y servicios"],
  ["seguridad", "Riesgo y alistamiento"],
];
const POR_PESTANA = {
  producto: ["aliados", "ejes-tematicos", "accesos-viales", "temporadas", "publicos-objetivo", "servicios-incluidos", "talento-humano", "equipamiento"],
  seguridad: ["riesgos", "requisitos-legales", "entidades-emergencia", "sostenibilidad", "alistamiento"],
};

/** Una ficha 1:1 (ubicación, caracterización, condición comercial): se muestra y se edita con PUT. */
function SeccionFicha({ base, ficha, datos, onGuardada }) {
  const [editando, setEditando] = useState(false);
  const guardar = async (payload) => {
    await api.put(`${base}/${ficha.ruta}/`, payload);
    setEditando(false);
    onGuardada(`${ficha.titulo} guardada.`);
  };
  return (
    <Tarjeta>
      <div className="mb-3 flex items-center justify-between">
        <h3 className="font-semibold text-slate-800">{ficha.titulo}</h3>
        <Boton tamano="sm" variante="secundario" onClick={() => setEditando(true)}>
          <Pencil className="size-4" /> {datos ? "Editar" : "Completar"}
        </Boton>
      </div>
      {datos ? (
        <dl className="grid gap-x-4 gap-y-1 text-sm sm:grid-cols-2">
          {ficha.campos
            .filter((c) => datos[c.nombre] !== null && datos[c.nombre] !== "" && datos[c.nombre] !== undefined)
            .map((c) => (
              <div key={c.nombre} className={c.tipo === "textarea" ? "sm:col-span-2" : ""}>
                <dt className="text-xs text-slate-500">{c.etiqueta}</dt>
                <dd className="text-slate-700">{c.tipo === "checkbox" ? (datos[c.nombre] ? "Sí" : "No") : String(datos[`${c.nombre}_nombre`] ?? datos[c.nombre])}</dd>
              </div>
            ))}
        </dl>
      ) : (
        <p className="text-sm text-amber-700">Sección sin diligenciar (requerida para publicar).</p>
      )}
      <Modal abierto={editando} titulo={`${ficha.titulo} del recorrido`} onCerrar={() => setEditando(false)} ancho="max-w-3xl">
        {editando && (
          <FormularioRecurso
            recurso={{ singular: ficha.singular, campos: ficha.campos }}
            inicial={datos ? { ...datos, id: "ficha" } : {}}
            onGuardar={guardar}
            onCancelar={() => setEditando(false)}
          />
        )}
      </Modal>
    </Tarjeta>
  );
}

export default function FichaRecorrido() {
  const { id } = useParams();
  const base = `/turismo/recorridos/${id}`;
  const ficha = useApi(`${base}/ficha/`);
  const avance = useApi(`${base}/avance/`);
  const [pestana, setPestana] = useState("ficha");
  const [aviso, setAviso] = useState(null);
  const [cambiando, setCambiando] = useState(null);

  const recargarTodo = (texto) => {
    if (texto) setAviso({ tipo: "exito", texto });
    ficha.recargar();
    avance.recargar();
  };

  const cambiarEstado = async (estado) => {
    setCambiando(estado);
    setAviso(null);
    try {
      await api.post(`${base}/cambiar-estado/`, { estado });
      recargarTodo(`Estado cambiado a ${estado.toLowerCase()}.`);
    } catch (e) {
      setAviso({ tipo: "error", texto: mensajeError(e) });
    } finally {
      setCambiando(null);
    }
  };

  const recorrido = ficha.datos?.recorrido;
  const faltantes = avance.datos?.faltantes_para_publicar || [];

  return (
    <div>
      <Link to="/panel/gestion/turismo-recorridos" className="mb-4 inline-flex items-center gap-1 text-sm font-medium text-teal-700 hover:underline">
        <ArrowLeft className="size-4" /> Volver a recorridos
      </Link>
      <EstadoCarga cargando={ficha.cargando && !ficha.datos} error={ficha.error} recargar={ficha.recargar}>
        {recorrido && (
          <>
            <div className="mb-6 flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
              <div>
                <p className="text-sm text-slate-500">Ficha técnica del recorrido · {recorrido.prestador_lider_nombre}</p>
                <h1 className="text-2xl font-bold text-slate-800">{recorrido.nombre_comercial}</h1>
                {recorrido.eslogan && <p className="italic text-slate-500">{recorrido.eslogan}</p>}
                <div className="mt-2 flex flex-wrap items-center gap-2">
                  <Insignia valor={recorrido.estado_codigo} />
                  <span className="text-sm text-slate-500">{recorrido.modalidad_nombre}</span>
                  {recorrido.estado_codigo === "PUBLICADO" && (
                    <Link to={`/turismo/${recorrido.id}`} className="inline-flex items-center gap-1 text-sm font-medium text-teal-700 hover:underline">
                      Ver en el sitio <ExternalLink className="size-3.5" />
                    </Link>
                  )}
                </div>
                <div className="mt-2 flex flex-wrap gap-3 text-sm">
                  <Link to={`/panel/turismo/formularios/ficha-tecnica?recorrido=${recorrido.id}`} className="inline-flex items-center gap-1 font-medium text-teal-700 hover:underline">
                    <FileText className="size-4" /> Ficha técnica FT-TN-MV-01 (formato)
                  </Link>
                  <Link to={`/panel/turismo/formularios/portafolio?recorrido=${recorrido.id}`} className="inline-flex items-center gap-1 font-medium text-teal-700 hover:underline">
                    <ClipboardList className="size-4" /> Formulario de portafolio FRM-POR-MV-02
                  </Link>
                </div>
              </div>
              <div className="flex flex-wrap gap-2" aria-label="Cambiar estado">
                {ESTADOS_RECORRIDO.filter(([codigo]) => codigo !== recorrido.estado_codigo).map(([codigo, texto]) => (
                  <Boton
                    key={codigo}
                    tamano="sm"
                    variante={codigo === "PUBLICADO" ? "exito" : "secundario"}
                    cargando={cambiando === codigo}
                    disabled={Boolean(cambiando) || (codigo === "PUBLICADO" && faltantes.length > 0)}
                    title={codigo === "PUBLICADO" && faltantes.length ? "Complete la ficha mínima para publicar" : undefined}
                    onClick={() => cambiarEstado(codigo)}
                  >
                    {codigo === "PUBLICADO" ? "Publicar" : `Pasar a ${texto.toLowerCase()}`}
                  </Boton>
                ))}
              </div>
            </div>

            {aviso && <Alerta tipo={aviso.tipo} className="mb-4">{aviso.texto}</Alerta>}

            {avance.datos && (
              <div className="mb-6 grid gap-4 md:grid-cols-2">
                <Tarjeta>
                  <p className="text-sm font-medium text-slate-600">Alistamiento</p>
                  <p className="text-2xl font-bold text-slate-800">{avance.datos.porcentaje}%</p>
                  <div className="mt-2 h-2 rounded-full bg-slate-100">
                    <div className="h-2 rounded-full bg-teal-600" style={{ width: `${avance.datos.porcentaje}%` }} />
                  </div>
                  <p className="mt-1 text-xs text-slate-500">{avance.datos.items_cumplidos} de {avance.datos.items_totales} ítems cumplidos</p>
                </Tarjeta>
                <Tarjeta>
                  <p className="mb-1 text-sm font-medium text-slate-600">Para publicar</p>
                  {faltantes.length === 0 ? (
                    <p className="flex items-center gap-1 text-sm text-emerald-700"><CheckCircle2 className="size-4" /> La ficha mínima está completa.</p>
                  ) : (
                    <ul className="space-y-0.5 text-sm text-amber-700">
                      {faltantes.map((f) => <li key={f} className="flex items-center gap-1"><CircleAlert className="size-4" /> Falta: {f}</li>)}
                    </ul>
                  )}
                </Tarjeta>
              </div>
            )}

            <div className="mb-4 flex gap-1 overflow-x-auto border-b border-slate-200" role="tablist">
              {PESTANAS.map(([clave, texto]) => (
                <button
                  key={clave}
                  role="tab"
                  aria-selected={pestana === clave}
                  onClick={() => setPestana(clave)}
                  className={`whitespace-nowrap border-b-2 px-4 py-2 text-sm font-medium ${pestana === clave ? "border-teal-700 text-teal-700" : "border-transparent text-slate-500 hover:text-slate-700"}`}
                >
                  {texto}
                </button>
              ))}
            </div>

            {pestana === "ficha" && (
              <div className="grid gap-4 lg:grid-cols-2">
                {FICHAS_RECORRIDO.map((f) => (
                  <SeccionFicha key={f.ruta} base={base} ficha={f} datos={ficha.datos[f.ruta.replace("-", "_")]} onGuardada={recargarTodo} />
                ))}
                <Tarjeta>
                  <h3 className="mb-2 font-semibold text-slate-800">Datos generales</h3>
                  <p className="text-sm text-slate-600">{recorrido.descripcion_experiencia || "Sin descripción de la experiencia."}</p>
                  <Link to={`/panel/gestion/turismo-recorridos`} className="mt-3 inline-block text-sm font-medium text-teal-700 hover:underline">
                    Editar nombre, modalidad y descripción en la lista de recorridos
                  </Link>
                </Tarjeta>
              </div>
            )}

            {pestana === "guion" && (
              <div className="grid gap-4 md:grid-cols-2">
                {PARTES_RECORRIDO.map(([clave, titulo]) => {
                  const lista = ficha.datos[{ "turismo-estaciones": "estaciones", "turismo-tarifas": "tarifas", "turismo-momentos": "momentos_destacados", "turismo-articulaciones": "articulaciones_potenciales" }[clave]] || [];
                  return (
                    <Tarjeta key={clave}>
                      <div className="mb-2 flex items-center justify-between">
                        <h3 className="font-semibold text-slate-800">{titulo} <span className="text-sm font-normal text-slate-400">({lista.length})</span></h3>
                        <Link to={`/panel/gestion/${clave}?recorrido=${id}`} className="text-sm font-medium text-teal-700 hover:underline">Gestionar</Link>
                      </div>
                      <ul className="space-y-1 text-sm text-slate-600">
                        {lista.slice(0, 6).map((x) => (
                          <li key={x.id} className="truncate">• {x.nombre || x.descripcion || x.prestador_nombre || `${x.tipo_nombre}: ${x.visitantes_desde}–${x.visitantes_hasta ?? "∞"} visitantes · $${Number(x.valor_cop).toLocaleString("es-CO")}`}</li>
                        ))}
                        {lista.length === 0 && <li className="text-slate-400">Sin registros.</li>}
                      </ul>
                    </Tarjeta>
                  );
                })}
              </div>
            )}

            {POR_PESTANA[pestana] && (
              <div className="grid gap-4 lg:grid-cols-2">
                {RELACIONES_RECORRIDO.filter((r) => POR_PESTANA[pestana].includes(r.ruta)).map((r) => (
                  <EditorRelacion key={r.ruta} base={base} relacion={r} onCambio={avance.recargar} />
                ))}
              </div>
            )}
          </>
        )}
      </EstadoCarga>
    </div>
  );
}
