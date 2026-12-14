const pesos = new Intl.NumberFormat("es-CO", { style: "currency", currency: "COP", maximumFractionDigits: 0 });

export const dinero = (valor) => (valor === null || valor === undefined || valor === "" ? "-" : pesos.format(Number(valor)));

const aFecha = (valor) => new Date(valor.length === 10 ? `${valor}T00:00:00` : valor);

export const fecha = (valor, opciones = { day: "numeric", month: "short", year: "numeric" }) =>
  valor ? aFecha(valor).toLocaleDateString("es-CO", opciones) : "-";

export const fechaLarga = (valor) => fecha(valor, { weekday: "long", day: "numeric", month: "long", year: "numeric" });

export const fechaHora = (valor) =>
  valor ? new Date(valor).toLocaleString("es-CO", { dateStyle: "medium", timeStyle: "short" }) : "-";

export const hora = (valor) => (valor ? valor.slice(0, 5) : "");

export const duracion = (minutos) => {
  const horas = Math.floor(minutos / 60);
  const resto = minutos % 60;
  return [horas && `${horas} h`, resto && `${resto} min`].filter(Boolean).join(" ") || "0 min";
};

export const hoyISO = () => new Date().toLocaleDateString("en-CA");

export const lineas = (texto) => (texto || "").split("\n").map((l) => l.trim()).filter(Boolean);

export const COLORES_ESTADO = {
  PENDIENTE: "bg-amber-100 text-amber-800",
  CONFIRMADA: "bg-sky-100 text-sky-800",
  PAGADA: "bg-emerald-100 text-emerald-800",
  COMPLETADA: "bg-slate-200 text-slate-700",
  CANCELADA: "bg-red-100 text-red-700",
  APROBADO: "bg-emerald-100 text-emerald-800",
  RECHAZADO: "bg-red-100 text-red-700",
  ERROR: "bg-red-100 text-red-700",
  ANULADO: "bg-slate-200 text-slate-700",
  VIGENTE: "bg-emerald-100 text-emerald-800",
  PROGRAMADA: "bg-sky-100 text-sky-800",
  VENCIDA: "bg-slate-200 text-slate-700",
  INACTIVA: "bg-slate-200 text-slate-700",
  FINALIZADA: "bg-slate-200 text-slate-700",
  PUBLICADO: "bg-emerald-100 text-emerald-800",
  BORRADOR: "bg-amber-100 text-amber-800",
  INACTIVO: "bg-slate-200 text-slate-700",
  VALIDADO: "bg-sky-100 text-sky-800",
  DILIGENCIADO: "bg-violet-100 text-violet-800",
};

export const NOMBRES_ESTADO = {
  CONFIRMADA: "Confirmar",
  PAGADA: "Marcar como pagada",
  COMPLETADA: "Marcar como completada",
  CANCELADA: "Cancelar reserva",
};

/** Cuenta regresiva en días hasta una fecha ISO (AAAA-MM-DD): "Termina hoy", "Queda 1 día", "Quedan 5 días". */
export const cuentaRegresiva = (fechaFin) => {
  if (!fechaFin) return "";
  const dias = Math.round((new Date(`${fechaFin}T00:00:00`) - new Date(`${hoyISO()}T00:00:00`)) / 86400000);
  if (dias < 0) return "Finalizada";
  if (dias === 0) return "Termina hoy";
  return dias === 1 ? "Queda 1 día" : `Quedan ${dias} días`;
};
