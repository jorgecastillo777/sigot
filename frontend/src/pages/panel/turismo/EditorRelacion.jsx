import { Pencil, Plus, Trash2 } from "lucide-react";
import { useState } from "react";

import api, { mensajeError } from "../../../api/cliente";
import { Alerta, Boton, EstadoCarga, Insignia, Modal } from "../../../components/ui";
import { useApi } from "../../../hooks/useApi";
import { fecha } from "../../../utils/formato";
import FormularioRecurso from "../FormularioRecurso";

/** Texto corto de los datos extra de una fila (cumplido, cantidades, detalle...). */
function resumenFila(fila, relacion) {
  return relacion.campos
    .map((c) => {
      const valor = fila[`${c.nombre}_nombre`] ?? fila[c.nombre];
      if (valor === null || valor === undefined || valor === "") return null;
      if (c.tipo === "checkbox") return null;
      if (c.tipo === "date") return `${c.etiqueta}: ${fecha(valor)}`;
      return c.tipo === "textarea" ? null : `${c.etiqueta}: ${valor}`;
    })
    .filter(Boolean)
    .join(" · ");
}

/**
 * Editor de una tabla de llave compuesta (recorrido × elemento o prestador × elemento).
 * base: "/turismo/recorridos/5"  ·  relacion: entrada de RELACIONES_RECORRIDO / RELACIONES_PRESTADOR.
 */
export default function EditorRelacion({ base, relacion, onCambio }) {
  const url = `${base}/${relacion.ruta}/`;
  const { datos, cargando, error, recargar } = useApi(url);
  const [edicion, setEdicion] = useState(null);
  const [aviso, setAviso] = useState(null);
  const filas = datos || [];
  const usados = new Set(filas.map((f) => f.id));

  const recurso = {
    singular: relacion.etiqueta.toLowerCase(),
    campos: [
      {
        nombre: relacion.elemento, etiqueta: relacion.etiqueta, tipo: "select", requerido: true, soloCrear: true, ancho: "completo",
        opciones: { ...relacion.opciones, filtrar: (o) => !usados.has(o.id) && o.esta_activo !== false },
      },
      ...relacion.campos,
    ],
  };

  const guardar = async (payload) => {
    if (edicion?.id) await api.patch(`${url}${edicion.id}/`, payload);
    else await api.post(url, payload);
    setAviso({ tipo: "exito", texto: edicion?.id ? "Cambios guardados." : "Agregado correctamente." });
    setEdicion(null);
    recargar();
    onCambio?.();
  };

  const quitar = async (fila) => {
    if (!window.confirm(`¿Quitar «${fila.nombre}» de ${relacion.titulo.toLowerCase()}?`)) return;
    try {
      await api.delete(`${url}${fila.id}/`);
      setAviso({ tipo: "exito", texto: "Elemento quitado." });
      recargar();
      onCambio?.();
    } catch (e) {
      setAviso({ tipo: "error", texto: mensajeError(e) });
    }
  };

  const tieneCumplido = relacion.campos.some((c) => c.nombre === "esta_cumplido");

  return (
    <section className="rounded-2xl bg-white p-4 shadow-sm ring-1 ring-slate-200">
      <div className="mb-3 flex items-center justify-between gap-2">
        <h3 className="font-semibold text-slate-800">
          {relacion.titulo} <span className="text-sm font-normal text-slate-400">({filas.length})</span>
        </h3>
        <Boton tamano="sm" variante="secundario" onClick={() => setEdicion({})}>
          <Plus className="size-4" /> Agregar
        </Boton>
      </div>
      {aviso && <Alerta tipo={aviso.tipo} className="mb-3">{aviso.texto}</Alerta>}
      <EstadoCarga cargando={cargando && !datos} error={error} recargar={recargar}>
        {filas.length === 0 ? (
          <p className="text-sm text-slate-500">Sin registros todavía.</p>
        ) : (
          <ul className="divide-y divide-slate-100">
            {filas.map((fila) => (
              <li key={fila.id} className="flex items-start justify-between gap-3 py-2">
                <div className="min-w-0">
                  <p className="text-sm font-medium text-slate-700">
                    {fila.nombre}{" "}
                    {tieneCumplido && <Insignia valor={fila.esta_cumplido ? "APROBADO" : "PENDIENTE"} texto={fila.esta_cumplido ? "Cumplido" : "Pendiente"} className="ml-1" />}
                  </p>
                  {resumenFila(fila, relacion) && <p className="truncate text-xs text-slate-500">{resumenFila(fila, relacion)}</p>}
                </div>
                <div className="flex shrink-0 gap-1">
                  <button onClick={() => setEdicion(fila)} className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100" title="Editar" aria-label={`Editar ${fila.nombre}`}>
                    <Pencil className="size-4" />
                  </button>
                  <button onClick={() => quitar(fila)} className="rounded-lg p-1.5 text-red-500 hover:bg-red-50" title="Quitar" aria-label={`Quitar ${fila.nombre}`}>
                    <Trash2 className="size-4" />
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </EstadoCarga>
      <Modal abierto={edicion !== null} titulo={edicion?.id ? `Editar: ${edicion.nombre}` : `Agregar a ${relacion.titulo.toLowerCase()}`} onCerrar={() => setEdicion(null)} ancho="max-w-2xl">
        {edicion !== null && <FormularioRecurso recurso={recurso} inicial={edicion} onGuardar={guardar} onCancelar={() => setEdicion(null)} />}
      </Modal>
    </section>
  );
}
