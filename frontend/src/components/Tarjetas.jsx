import { CalendarDays, Clock, MapPin, Tag } from "lucide-react";
import { Link } from "react-router";

import { dinero, fecha } from "../utils/formato";
import { Imagen } from "./ui";

export function TarjetaPaquete({ paquete }) {
  const conOferta = paquete.oferta && Number(paquete.descuento_persona) > 0;
  return (
    <Link
      to={`/paquetes/${paquete.id}`}
      className="group flex flex-col overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-200 transition hover:-translate-y-0.5 hover:shadow-md"
    >
      <div className="relative">
        <Imagen src={paquete.imagen} alt={paquete.nombre} className="h-48 w-full transition group-hover:scale-[1.02]" />
        {conOferta && (
          <span className="absolute left-3 top-3 inline-flex items-center gap-1 rounded-full bg-orange-500 px-2.5 py-1 text-xs font-bold text-white shadow">
            <Tag className="size-3" /> {paquete.oferta.etiqueta}
          </span>
        )}
        <span className="absolute bottom-3 right-3 rounded-full bg-white/90 px-2.5 py-1 text-xs font-semibold text-slate-700">
          <Clock className="mr-1 inline size-3" />
          {paquete.duracion_dias} días / {paquete.noches} noches
        </span>
      </div>
      <div className="flex flex-1 flex-col gap-2 p-4">
        <p className="flex items-center gap-1 text-xs font-medium text-teal-700">
          <MapPin className="size-3.5" /> {paquete.destinos?.map((d) => d.nombre).join(" · ")}
        </p>
        <h3 className="text-lg font-bold leading-snug text-slate-800 group-hover:text-teal-700">{paquete.nombre}</h3>
        <p className="line-clamp-2 text-sm text-slate-500">{paquete.descripcion_corta}</p>
        <div className="mt-auto flex items-end justify-between pt-3">
          <div>
            {conOferta && <p className="text-sm text-slate-400 line-through">{dinero(paquete.precio_persona)}</p>}
            <p className="text-xl font-extrabold text-slate-800">{dinero(paquete.precio_final)}</p>
            <p className="text-xs text-slate-500">por persona</p>
          </div>
          {paquete.proxima_salida && (
            <p className="text-right text-xs text-slate-500">
              <CalendarDays className="mr-1 inline size-3.5" />
              Sale {fecha(paquete.proxima_salida.fecha_salida, { day: "numeric", month: "short" })}
              <br />
              {paquete.proxima_salida.cupos_disponibles} cupos
            </p>
          )}
        </div>
      </div>
    </Link>
  );
}

export function TarjetaDestino({ destino }) {
  return (
    <Link to={`/destinos/${destino.id}`} className="group relative block h-64 overflow-hidden rounded-2xl shadow-sm">
      <Imagen src={destino.imagen} alt={destino.nombre} className="absolute inset-0 h-full w-full transition duration-500 group-hover:scale-105" />
      <div className="absolute inset-0 bg-gradient-to-t from-slate-900/80 via-slate-900/10 to-transparent" />
      <div className="absolute inset-x-0 bottom-0 p-4 text-white">
        {destino.categoria_nombre && (
          <span className="mb-1 inline-block rounded-full bg-white/20 px-2 py-0.5 text-xs backdrop-blur">{destino.categoria_nombre}</span>
        )}
        <h3 className="text-xl font-bold">{destino.nombre}</h3>
        <p className="flex items-center gap-1 text-sm text-white/80">
          <MapPin className="size-3.5" /> {destino.ciudad}, {destino.departamento}
        </p>
      </div>
    </Link>
  );
}
