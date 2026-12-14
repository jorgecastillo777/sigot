import { AlertCircle, CheckCircle2, ChevronLeft, ChevronRight, Info, Loader2, SearchX, X } from "lucide-react";
import { useEffect } from "react";

import { COLORES_ESTADO } from "../utils/formato";

const VARIANTES = {
  primario: "bg-teal-700 text-white hover:bg-teal-800 shadow-sm",
  acento: "bg-orange-500 text-white hover:bg-orange-600 shadow-sm",
  secundario: "bg-white text-slate-700 ring-1 ring-slate-300 hover:bg-slate-50",
  peligro: "bg-red-600 text-white hover:bg-red-700",
  exito: "bg-emerald-600 text-white hover:bg-emerald-700",
  fantasma: "text-slate-600 hover:bg-slate-100",
};
const TAMANOS = { sm: "px-3 py-1.5 text-sm", md: "px-4 py-2", lg: "px-6 py-3 text-base" };

export function Boton({ variante = "primario", tamano = "md", cargando = false, className = "", children, disabled, ...props }) {
  return (
    <button
      type="button"
      className={`inline-flex items-center justify-center gap-2 rounded-lg font-medium transition disabled:cursor-not-allowed disabled:opacity-60 ${VARIANTES[variante]} ${TAMANOS[tamano]} ${className}`}
      disabled={disabled || cargando}
      {...props}
    >
      {cargando && <Loader2 className="size-4 animate-spin" />}
      {children}
    </button>
  );
}

export function Campo({ etiqueta, error, ayuda, como = "input", className = "", children, ...props }) {
  const id = props.id || props.name;
  const clases = `w-full rounded-lg border bg-white px-3 py-2 text-slate-800 outline-none transition placeholder:text-slate-400 focus:ring-2 disabled:bg-slate-100 ${
    error ? "border-red-400 focus:ring-red-100" : "border-slate-300 focus:border-teal-600 focus:ring-teal-100"
  }`;
  let control;
  if (como === "select") {
    control = (
      <select id={id} className={clases} aria-invalid={Boolean(error)} {...props}>
        {children}
      </select>
    );
  } else if (como === "textarea") {
    control = <textarea id={id} rows={3} className={clases} aria-invalid={Boolean(error)} {...props} />;
  } else {
    control = <input id={id} className={clases} aria-invalid={Boolean(error)} {...props} />;
  }
  return (
    <div className={className}>
      {etiqueta && (
        <label htmlFor={id} className="mb-1 block text-sm font-medium text-slate-700">
          {etiqueta}
          {props.required && <span className="text-red-500"> *</span>}
        </label>
      )}
      {control}
      {error ? <p className="mt-1 text-sm text-red-600">{error}</p> : ayuda && <p className="mt-1 text-xs text-slate-500">{ayuda}</p>}
    </div>
  );
}

export function Casilla({ etiqueta, error, className = "", ...props }) {
  return (
    <div className={className}>
      <label className="flex cursor-pointer items-start gap-2 text-sm text-slate-700">
        <input type="checkbox" className="mt-0.5 size-4 rounded accent-teal-700" {...props} />
        <span>{etiqueta}</span>
      </label>
      {error && <p className="mt-1 text-sm text-red-600">{error}</p>}
    </div>
  );
}

const ESTILOS_ALERTA = {
  error: ["bg-red-50 text-red-800 ring-red-200", AlertCircle],
  exito: ["bg-emerald-50 text-emerald-800 ring-emerald-200", CheckCircle2],
  info: ["bg-sky-50 text-sky-800 ring-sky-200", Info],
  aviso: ["bg-amber-50 text-amber-900 ring-amber-200", AlertCircle],
};

export function Alerta({ tipo = "info", children, className = "" }) {
  if (!children) return null;
  const [estilo, Icono] = ESTILOS_ALERTA[tipo];
  return (
    <div role={tipo === "error" ? "alert" : "status"} className={`flex items-start gap-2 rounded-lg p-3 text-sm ring-1 ${estilo} ${className}`}>
      <Icono className="mt-0.5 size-4 shrink-0" />
      <div>{children}</div>
    </div>
  );
}

export function Cargando({ texto = "Cargando...", className = "" }) {
  return (
    <div className={`flex flex-col items-center justify-center gap-2 py-12 text-slate-500 ${className}`}>
      <Loader2 className="size-8 animate-spin text-teal-700" />
      <p className="text-sm">{texto}</p>
      <p className="max-w-xs text-center text-xs text-slate-400">Si es la primera visita en un rato, el servidor puede tardar hasta un minuto en despertar.</p>
    </div>
  );
}

export function Vacio({ titulo = "No hay resultados", texto, children }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-12 text-center">
      <SearchX className="size-10 text-slate-300" />
      <p className="font-semibold text-slate-700">{titulo}</p>
      {texto && <p className="max-w-md text-sm text-slate-500">{texto}</p>}
      {children}
    </div>
  );
}

export function EstadoCarga({ cargando, error, recargar, children }) {
  if (error)
    return (
      <Alerta tipo="error">
        {error}{" "}
        {recargar && (
          <button className="font-semibold underline" onClick={recargar}>
            Reintentar
          </button>
        )}
      </Alerta>
    );
  if (cargando) return <Cargando />;
  return children;
}

export function Insignia({ valor, texto, className = "" }) {
  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${COLORES_ESTADO[valor] || "bg-slate-100 text-slate-700"} ${className}`}>
      {texto || valor}
    </span>
  );
}

export function Tarjeta({ className = "", children }) {
  return <div className={`rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200 ${className}`}>{children}</div>;
}

export function Paginacion({ datos, pagina, onCambiar }) {
  if (!datos?.total_pages || datos.total_pages <= 1) return null; // listas sin paginación (arreglos) no muestran controles
  return (
    <nav className="mt-6 flex items-center justify-center gap-3" aria-label="Paginación">
      <Boton variante="secundario" tamano="sm" disabled={!datos.previous} onClick={() => onCambiar(pagina - 1)}>
        <ChevronLeft className="size-4" /> Anterior
      </Boton>
      <span className="text-sm text-slate-600">
        Página {datos.page} de {datos.total_pages}
      </span>
      <Boton variante="secundario" tamano="sm" disabled={!datos.next} onClick={() => onCambiar(pagina + 1)}>
        Siguiente <ChevronRight className="size-4" />
      </Boton>
    </nav>
  );
}

export function Modal({ abierto, titulo, onCerrar, children, ancho = "max-w-lg" }) {
  useEffect(() => {
    if (!abierto) return undefined;
    const alPresionar = (e) => e.key === "Escape" && onCerrar();
    document.addEventListener("keydown", alPresionar);
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", alPresionar);
      document.body.style.overflow = "";
    };
  }, [abierto, onCerrar]);
  if (!abierto) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-slate-900/50 p-0 sm:items-center sm:p-4" onMouseDown={onCerrar}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label={titulo}
        className={`max-h-[92vh] w-full overflow-y-auto rounded-t-2xl bg-white shadow-xl sm:rounded-2xl ${ancho}`}
        onMouseDown={(e) => e.stopPropagation()}
      >
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-slate-200 bg-white px-5 py-3">
          <h2 className="text-lg font-semibold text-slate-800">{titulo}</h2>
          <button onClick={onCerrar} className="rounded-lg p-1 text-slate-500 hover:bg-slate-100" aria-label="Cerrar">
            <X className="size-5" />
          </button>
        </div>
        <div className="p-5">{children}</div>
      </div>
    </div>
  );
}

export function Titulo({ titulo, subtitulo, children }) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">{titulo}</h1>
        {subtitulo && <p className="mt-1 text-slate-500">{subtitulo}</p>}
      </div>
      {children && <div className="flex flex-wrap gap-2">{children}</div>}
    </div>
  );
}

export function Imagen({ src, alt, className = "" }) {
  return src ? (
    <img src={src} alt={alt} loading="lazy" className={`object-cover ${className}`} />
  ) : (
    <div className={`flex items-center justify-center bg-gradient-to-br from-teal-600 to-cyan-800 text-white/70 ${className}`}>Sin imagen</div>
  );
}
