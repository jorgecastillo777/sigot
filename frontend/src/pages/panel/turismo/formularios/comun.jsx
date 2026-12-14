import { ArrowLeft, FilePlus2, Printer, Save } from "lucide-react";
import { Link, useNavigate } from "react-router";

import { Alerta, Boton, Insignia } from "../../../../components/ui";

/** Barra superior de los formularios oficiales (no sale al imprimir). */
export function BarraFormulario({ ruta, recorridos, recorridoId, guardando, onGuardar, textoGuardar = "Guardar formulario" }) {
  const navegar = useNavigate();
  return (
    <div className="sticky top-16 z-20 -mx-4 mb-4 flex flex-wrap items-center gap-2 border-b border-slate-200 bg-slate-50/95 px-4 py-3 backdrop-blur sm:-mx-6 sm:px-6 print:hidden">
      <Link to="/panel/turismo/formularios" className="inline-flex items-center gap-1 text-sm text-slate-600 hover:text-teal-700">
        <ArrowLeft className="size-4" /> Formularios
      </Link>
      <select
        className="ml-auto max-w-xs rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
        value={recorridoId || ""}
        onChange={(e) => navegar(e.target.value ? `${ruta}?recorrido=${e.target.value}` : ruta)}
        aria-label="Abrir el formulario de un recorrido"
      >
        <option value="">Nuevo (en blanco)</option>
        {recorridos.map((r) => <option key={r.id} value={r.id}>{r.nombre}</option>)}
      </select>
      {recorridoId && (
        <Boton variante="secundario" onClick={() => navegar(ruta)}><FilePlus2 className="size-4" /> Nuevo</Boton>
      )}
      <Boton variante="secundario" onClick={() => window.print()}><Printer className="size-4" /> Imprimir / PDF</Boton>
      <Boton cargando={guardando} onClick={onGuardar}><Save className="size-4" /> {textoGuardar}</Boton>
    </div>
  );
}

/** Estado del último diligenciamiento del instrumento (borrador, diligenciado o validado). */
export function EstadoDiligenciamiento({ diligenciamiento, recorridoId }) {
  if (!diligenciamiento) return null;
  const d = diligenciamiento;
  return (
    <div className="mb-4 flex flex-wrap items-center gap-3 text-sm text-slate-600 print:hidden">
      <Insignia valor={d.estado} texto={d.estado_nombre} />
      <span>Elaborado por {d.elaborado_por}</span>
      {d.validado_por ? <span>· Validado por {d.validado_por}</span> : (
        d.estado === "DILIGENCIADO" && (
          <Link className="font-medium text-teal-700 hover:underline" to={`/panel/turismo/diligenciamientos/${d.id}/validar`}>Validar (facilitador / OGD)</Link>
        )
      )}
      {recorridoId && <Link className="font-medium text-teal-700 hover:underline" to={`/panel/turismo/recorridos/${recorridoId}`}>Ver ficha del recorrido</Link>}
    </div>
  );
}

export function ResumenErrores({ errores, general }) {
  const total = Object.keys(errores).length;
  if (!total && !general) return null;
  return (
    <Alerta tipo="error" className="mb-4 print:hidden">
      {general || `Revise ${total === 1 ? "el campo marcado" : `los ${total} campos marcados`} en rojo antes de guardar.`}
    </Alerta>
  );
}

/** "" -> null y textos numéricos -> número, para enviar a la API. */
export const num = (v) => (v === "" || v === null || v === undefined ? null : Number(v));
export const vacio = (v) => v === "" || v === null || v === undefined || (typeof v === "string" && !v.trim());

/** Quita el prefijo "Nivel 1 - " del catálogo de dificultad, como en el formato de portafolio. */
export const nombreCorto = (nombre) => nombre.replace(/^Nivel \d+ - /, "");
