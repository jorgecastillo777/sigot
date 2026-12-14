import { Leaf, Plus, Trash2 } from "lucide-react";

/*
 * Piezas visuales para llevar los formatos Word a la web con el mismo aspecto:
 * encabezado con código y versión, bloques numerados, filas "etiqueta | respuesta",
 * casillas [  ] y líneas para escribir. También se ven bien al imprimir (Ctrl + P).
 */

const BORDE = "border border-slate-400";

export function EncabezadoDocumento({ titulo, subtitulo, codigo, version, extra }) {
  return (
    <table className={`w-full border-collapse text-sm ${BORDE}`}>
      <tbody>
        <tr>
          <td rowSpan={2} className={`${BORDE} w-44 bg-teal-800 p-3 text-center align-middle text-white print:bg-teal-800`}>
            <Leaf className="mx-auto mb-1 size-7" />
            <p className="text-[11px] font-bold uppercase leading-tight">Turismo de naturaleza &amp; negocios verdes</p>
            <p className="mt-1 text-xs italic">Madrevieja Videles · Valle del Cauca</p>
          </td>
          <td className={`${BORDE} p-3 text-center font-bold uppercase text-slate-800`}>{titulo}</td>
          <td className={`${BORDE} w-48 p-3 text-xs text-slate-700`}>
            <p><b>Código:</b> {codigo}</p>
            <p><b>Versión:</b> {version}</p>
          </td>
        </tr>
        <tr>
          <td className={`${BORDE} p-2 text-center text-xs text-slate-600`}>{subtitulo}</td>
          <td className={`${BORDE} p-2 text-xs text-slate-700`}>{extra}</td>
        </tr>
      </tbody>
    </table>
  );
}

export function Instrucciones({ titulo, children }) {
  return (
    <p className="my-4 rounded border-l-4 border-teal-700 bg-teal-50 p-3 text-sm text-slate-700 print:bg-white">
      <b>{titulo}</b> {children}
    </p>
  );
}

export function Bloque({ titulo, nota, children }) {
  return (
    <section className="mt-6 break-inside-avoid-page">
      <h2 className="bg-teal-800 px-3 py-2 text-sm font-bold uppercase tracking-wide text-white">{titulo}</h2>
      {nota && <p className="border-x border-slate-400 bg-slate-50 px-3 py-2 text-xs italic text-slate-600">{nota}</p>}
      <div className={`${BORDE} border-t-0`}>{children}</div>
    </section>
  );
}

/** Fila del formato: etiqueta numerada a la izquierda, respuesta a la derecha. */
export function Fila({ numero, etiqueta, ayuda, error, children, requerido }) {
  return (
    <div className="grid border-b border-slate-300 last:border-b-0 md:grid-cols-[minmax(0,17rem)_1fr]">
      <div className="border-slate-300 bg-slate-50 p-3 text-sm font-semibold text-slate-800 md:border-r print:bg-slate-50">
        {numero && <span>{numero}. </span>}
        {etiqueta}
        {requerido && <span className="text-red-600 print:hidden"> *</span>}
        {ayuda && <p className="mt-1 text-xs font-normal italic text-slate-500">{ayuda}</p>}
      </div>
      <div className="min-w-0 space-y-2 p-3 text-sm text-slate-800" data-error={error ? "si" : undefined}>
        {children}
        {error && <p className="text-sm font-medium text-red-600 print:hidden">{error}</p>}
      </div>
    </div>
  );
}

const LINEA = "min-w-0 border-0 border-b border-dashed border-slate-400 bg-transparent px-1 py-0.5 text-slate-900 outline-none placeholder:text-slate-400 focus:border-solid focus:border-teal-700 print:placeholder:text-transparent";

/** Espacio para escribir "______" (input con línea inferior). */
export function Linea({ etiqueta, className = "", ancho, ...props }) {
  if (!etiqueta) return <input className={`${LINEA} ${ancho || "w-full"} ${className}`} {...props} />;
  return (
    <label className={`inline-flex min-w-0 items-baseline gap-1 ${className}`}>
      <span className="shrink-0 font-medium text-slate-700">{etiqueta}</span>
      <input className={`${LINEA} ${ancho || "w-full flex-1"}`} {...props} />
    </label>
  );
}

/** Varias líneas de texto (relatos, descripciones). */
export function Texto({ etiqueta, filas = 3, maximo, value, ...props }) {
  return (
    <label className="block">
      {etiqueta && <span className="mb-1 block font-medium text-slate-700">{etiqueta}</span>}
      <textarea
        rows={filas}
        maxLength={maximo}
        value={value}
        className="w-full resize-y rounded border border-dashed border-slate-400 bg-[repeating-linear-gradient(transparent,transparent_23px,#e2e8f0_24px)] px-2 py-1 leading-6 outline-none focus:border-solid focus:border-teal-700 print:border-none"
        {...props}
      />
      {maximo && <span className="block text-right text-xs text-slate-400 print:hidden">{(value || "").length}/{maximo}</span>}
    </label>
  );
}

/** Casilla "[  ] Texto" del formato. */
export function Marca({ children, className = "", ...props }) {
  return (
    <label className={`inline-flex cursor-pointer items-start gap-2 ${className}`}>
      <input type="checkbox" className="mt-0.5 size-4 shrink-0 rounded-sm border-slate-500 accent-teal-700" {...props} />
      <span>{children}</span>
    </label>
  );
}

/** Opción única "( ) A  ( ) B". */
export function Opcion({ children, className = "", ...props }) {
  return (
    <label className={`inline-flex cursor-pointer items-center gap-1.5 ${className}`}>
      <input type="radio" className="size-4 accent-teal-700" {...props} />
      <span>{children}</span>
    </label>
  );
}

export function Seleccion({ children, className = "", ...props }) {
  return (
    <select className={`min-w-0 border-0 border-b border-dashed border-slate-400 bg-transparent py-0.5 outline-none focus:border-teal-700 ${className}`} {...props}>
      {children}
    </select>
  );
}

const numero = (v) => (v === "" || v === null || v === undefined ? null : Number(v));

/** Tarifas por persona según el tamaño del grupo: "Grupo [1]-[3] pax: $[____]". */
export function TablaTarifas({ filas, onCambiar }) {
  const cambiar = (i, campo, valor) => onCambiar(filas.map((f, j) => (j === i ? { ...f, [campo]: numero(valor) } : f)));
  return (
    <div className="space-y-2">
      {filas.map((f, i) => (
        <div key={i} className="flex flex-wrap items-baseline gap-2">
          <span className="font-medium">Grupo</span>
          <Linea type="number" min={1} ancho="w-14" value={f.desde ?? ""} onChange={(e) => cambiar(i, "desde", e.target.value)} aria-label="Desde (personas)" />
          <span>a</span>
          <Linea type="number" min={1} ancho="w-14" placeholder="o más" value={f.hasta ?? ""} onChange={(e) => cambiar(i, "hasta", e.target.value)} aria-label="Hasta (personas)" />
          <span>pax: $</span>
          <Linea type="number" min={0} step={1000} ancho="w-32" value={f.valor ?? ""} onChange={(e) => cambiar(i, "valor", e.target.value)} aria-label="Valor por persona (COP)" />
          {filas.length > 1 && (
            <button type="button" className="text-slate-400 hover:text-red-600 print:hidden" onClick={() => onCambiar(filas.filter((_, j) => j !== i))} aria-label="Quitar rango">
              <Trash2 className="size-4" />
            </button>
          )}
        </div>
      ))}
      <button type="button" className="inline-flex items-center gap-1 text-sm font-medium text-teal-700 hover:underline print:hidden"
        onClick={() => onCambiar([...filas, { desde: null, hasta: null, valor: null }])}>
        <Plus className="size-4" /> Agregar rango de grupo
      </button>
    </div>
  );
}

export const TARIFAS_FORMATO = [
  { desde: 1, hasta: 3, valor: null },
  { desde: 4, hasta: 8, valor: null },
  { desde: 9, hasta: null, valor: null },
];

/** Convierte "06:00:00" en "06:00" para los campos de hora. */
export const horaCorta = (valor) => (valor ? String(valor).slice(0, 5) : "");

/** Valida las tarifas como el backend: valores, rangos válidos y sin cruces. */
export function errorTarifas(filas) {
  const llenas = filas.filter((f) => f.valor !== null && f.valor !== undefined);
  if (!llenas.length) return "Registre al menos una tarifa por persona.";
  if (filas.some((f) => f.valor === null || f.valor === undefined)) return "Complete el valor de cada rango o quítelo.";
  if (filas.some((f) => f.valor < 0 || (f.desde !== null && f.desde < 1))) return "Los valores y rangos deben ser positivos.";
  if (filas.some((f) => f.desde && f.hasta && f.hasta < f.desde)) return "En cada rango, «hasta» debe ser mayor o igual que «desde».";
  const rangos = filas.map((f) => [f.desde || 1, f.hasta || 10000]).sort((a, b) => a[0] - b[0]);
  for (let i = 1; i < rangos.length; i += 1) if (rangos[i][0] <= rangos[i - 1][1]) return "Los rangos de visitantes se cruzan; revíselos.";
  return null;
}

/** Lleva la vista al primer campo con error. */
export function irAlPrimerError() {
  requestAnimationFrame(() => document.querySelector("[data-error='si']")?.scrollIntoView({ behavior: "smooth", block: "center" }));
}

export const aNumero = numero;
