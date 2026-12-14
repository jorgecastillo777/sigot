import { ArrowLeft, ImagePlus, Pencil, Plus, Search, Trash2 } from "lucide-react";
import { useState } from "react";
import { Link, useParams, useSearchParams } from "react-router";

import api, { mensajeError } from "../../api/cliente";
import NoEncontrado from "../NoEncontrado";
import { Alerta, Boton, EstadoCarga, Insignia, Modal, Paginacion, Titulo, Vacio } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useApi } from "../../hooks/useApi";
import { dinero, fecha } from "../../utils/formato";
import FormularioRecurso from "./FormularioRecurso";
import Galeria from "./Galeria";
import { RECURSOS } from "./recursos";

function Celda({ columna, fila }) {
  const valor = fila[columna.campo];
  if (columna.tipo === "booleano") return <Insignia valor={valor ? "APROBADO" : "INACTIVO"} texto={valor ? "Sí" : "No"} />;
  if (columna.tipo === "dinero") return dinero(valor);
  if (columna.tipo === "fecha") return fecha(valor);
  if (columna.tipo === "estado") return <Insignia valor={valor} texto={fila[columna.texto] || valor} />;
  return valor ?? "-";
}

export default function Gestion() {
  const { recurso: clave } = useParams();
  const recurso = RECURSOS[clave];
  const { usuario, esAdmin, tienePermiso } = useAuth();
  const [parametrosUrl] = useSearchParams();
  const [pagina, setPagina] = useState(1);
  const [busqueda, setBusqueda] = useState("");
  const [texto, setTexto] = useState("");
  const [edicion, setEdicion] = useState(null); // null | {} (nuevo) | {...datos}
  const [galeria, setGaleria] = useState(null);
  const [aviso, setAviso] = useState(null);
  const [cargandoFila, setCargandoFila] = useState(null);

  const filtrosUrl = Object.fromEntries((recurso?.filtroDesdeUrl || []).filter((p) => parametrosUrl.get(p)).map((p) => [p, parametrosUrl.get(p)]));
  const params = {
    ...(typeof recurso?.parametros === "function" ? recurso.parametros(usuario) : {}),
    ...filtrosUrl,
    ...(recurso?.sinPaginacion ? {} : { page: pagina, page_size: 15 }),
    ...(busqueda ? { search: busqueda } : {}),
    ...(recurso?.orden ? { ordering: recurso.orden } : {}),
  };
  const { datos, cargando, error, recargar } = useApi(recurso && tienePermiso(recurso.permiso) ? recurso.endpoint : null, params);

  if (!recurso) return <NoEncontrado />;
  if (!tienePermiso(recurso.permiso)) return <Alerta tipo="error">No tiene permiso para gestionar {recurso.titulo.toLowerCase()}.</Alerta>;

  const filas = Array.isArray(datos) ? datos : datos?.results || [];
  const columnas = recurso.columnas.filter((c) => !c.soloAdmin || esAdmin);

  const abrirEdicion = async (fila) => {
    setCargandoFila(fila.id);
    try {
      const { data } = await api.get(`${recurso.endpoint}${fila.id}/`);
      setEdicion(recurso.paraEditar ? recurso.paraEditar(data) : data);
    } catch (e) {
      setAviso({ tipo: "error", texto: mensajeError(e) });
    } finally {
      setCargandoFila(null);
    }
  };

  const guardar = async (payload) => {
    if (edicion?.id) await api.patch(`${recurso.endpoint}${edicion.id}/`, payload);
    else await api.post(recurso.endpoint, { ...filtrosUrl, ...payload });
    const fin = recurso.femenino ? "a" : "o";
    setAviso({ tipo: "exito", texto: `${recurso.singular[0].toUpperCase()}${recurso.singular.slice(1)} ${edicion?.id ? `actualizad${fin}` : `cread${fin}`} correctamente.` });
    setEdicion(null);
    recargar();
  };

  const eliminar = async (fila) => {
    if (!window.confirm(`¿Eliminar este registro (${fila.nombre || fila.titulo || fila.codigo || fila.id})? Esta acción no se puede deshacer.`)) return;
    try {
      await api.delete(`${recurso.endpoint}${fila.id}/`);
      setAviso({ tipo: "exito", texto: "Registro eliminado." });
      recargar();
    } catch (e) {
      setAviso({ tipo: "error", texto: mensajeError(e) });
    }
  };

  const ejecutar = async (accion, fila) => {
    if (accion.confirmar && !window.confirm(accion.confirmar)) return;
    setCargandoFila(fila.id);
    try {
      await accion.ejecutar(fila);
      if (accion.exito) setAviso({ tipo: "exito", texto: accion.exito });
      if (!accion.sinRecargar) recargar();
    } catch (e) {
      setAviso({ tipo: "error", texto: mensajeError(e) });
    } finally {
      setCargandoFila(null);
    }
  };

  return (
    <div>
      {clave.startsWith("turismo-") && (
        <Link
          to={filtrosUrl.recorrido ? `/panel/turismo/recorridos/${filtrosUrl.recorrido}` : filtrosUrl.prestador ? `/panel/turismo/prestadores/${filtrosUrl.prestador}` : "/panel/turismo"}
          className="mb-3 inline-flex items-center gap-1 text-sm font-medium text-teal-700 hover:underline"
        >
          <ArrowLeft className="size-4" /> {filtrosUrl.recorrido ? "Volver a la ficha técnica" : filtrosUrl.prestador ? "Volver al prestador" : "Turismo de naturaleza"}
        </Link>
      )}
      <Titulo titulo={recurso.titulo} subtitulo={Object.keys(filtrosUrl).length ? "Filtrado desde otra sección." : undefined}>
        {Object.keys(filtrosUrl).length > 0 && (
          <Link to={`/panel/gestion/${clave}`} className="self-center text-sm font-medium text-teal-700 hover:underline">
            Ver todos
          </Link>
        )}
        {!recurso.sinCrear && (
          <Boton onClick={() => setEdicion({ ...filtrosUrl })}>
            <Plus className="size-4" /> {recurso.femenino ? "Nueva" : "Nuevo"}
          </Boton>
        )}
      </Titulo>

      {aviso && (
        <Alerta tipo={aviso.tipo} className="mb-4">
          {aviso.texto}
        </Alerta>
      )}

      {!recurso.sinPaginacion && (
        <form
          className="mb-4 flex max-w-md gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            setPagina(1);
            setBusqueda(texto.trim());
          }}
        >
          <div className="relative flex-1">
            <Search className="absolute left-3 top-2.5 size-4 text-slate-400" />
            <input
              value={texto}
              onChange={(e) => setTexto(e.target.value)}
              placeholder="Buscar..."
              aria-label="Buscar"
              className="w-full rounded-lg border border-slate-300 py-2 pl-9 pr-3 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
            />
          </div>
          <Boton type="submit" variante="secundario">Buscar</Boton>
        </form>
      )}

      <EstadoCarga cargando={cargando && !datos} error={error} recargar={recargar}>
        {filas.length === 0 ? (
          <Vacio titulo={busqueda ? "Sin resultados" : `Aún no hay ${recurso.femenino ? "ninguna" : "ningún"} ${recurso.singular}`} texto={busqueda ? "Pruebe con otra búsqueda." : `Use el botón «${recurso.femenino ? "Nueva" : "Nuevo"}» para crear ${recurso.femenino ? "la primera" : "el primero"}.`} />
        ) : (
          <div className="overflow-x-auto rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  {columnas.map((c) => (
                    <th key={c.campo} className="whitespace-nowrap px-4 py-3 font-semibold">{c.titulo}</th>
                  ))}
                  <th className="px-4 py-3 text-right font-semibold">Acciones</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filas.map((fila) => (
                  <tr key={fila.id} className={`hover:bg-slate-50 ${cargandoFila === fila.id ? "opacity-50" : ""}`}>
                    {columnas.map((c) => (
                      <td key={c.campo} className="max-w-xs truncate whitespace-nowrap px-4 py-3 text-slate-700">
                        <Celda columna={c} fila={fila} />
                      </td>
                    ))}
                    <td className="px-4 py-3">
                      <div className="flex flex-wrap justify-end gap-1">
                        {(recurso.acciones || [])
                          .filter((a) => !a.visible || a.visible(fila))
                          .map((a) =>
                            a.ruta ? (
                              <Link key={a.texto} to={a.ruta(fila)} className="rounded-lg px-2 py-1 text-xs font-medium text-teal-700 hover:bg-teal-50">
                                {a.texto}
                              </Link>
                            ) : (
                              <button key={a.texto} onClick={() => ejecutar(a, fila)} className="rounded-lg px-2 py-1 text-xs font-medium text-teal-700 hover:bg-teal-50">
                                {a.texto}
                              </button>
                            ),
                          )}
                        {recurso.galeria && (
                          <button onClick={() => setGaleria(fila)} className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100" title="Imágenes" aria-label="Imágenes">
                            <ImagePlus className="size-4" />
                          </button>
                        )}
                        <button onClick={() => abrirEdicion(fila)} className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100" title="Editar" aria-label="Editar">
                          <Pencil className="size-4" />
                        </button>
                        {!recurso.sinEliminar && (
                          <button onClick={() => eliminar(fila)} className="rounded-lg p-1.5 text-red-500 hover:bg-red-50" title="Eliminar" aria-label="Eliminar">
                            <Trash2 className="size-4" />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Paginacion datos={datos} pagina={pagina} onCambiar={setPagina} />
      </EstadoCarga>

      <Modal abierto={edicion !== null} titulo={edicion?.id ? `Editar ${recurso.singular}` : `${recurso.femenino ? "Nueva" : "Nuevo"} ${recurso.singular}`} onCerrar={() => setEdicion(null)} ancho="max-w-3xl">
        {edicion !== null && <FormularioRecurso recurso={recurso} inicial={edicion} onGuardar={guardar} onCancelar={() => setEdicion(null)} />}
      </Modal>
      <Modal abierto={galeria !== null} titulo={`Imágenes: ${galeria?.nombre || ""}`} onCerrar={() => setGaleria(null)} ancho="max-w-2xl">
        {galeria && <Galeria endpoint={`${recurso.endpoint}${galeria.id}/`} />}
      </Modal>
    </div>
  );
}
