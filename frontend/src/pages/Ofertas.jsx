import { BadgePercent, CalendarClock } from "lucide-react";
import { Link } from "react-router";

import { EstadoCarga, Imagen, Titulo, Vacio } from "../components/ui";
import { useApi } from "../hooks/useApi";
import { cuentaRegresiva, dinero, fecha } from "../utils/formato";

export default function Ofertas() {
  const { datos, cargando, error, recargar } = useApi("/ofertas/vigentes/");
  return (
    <div className="mx-auto max-w-7xl px-4 py-10">
      <Titulo titulo="Ofertas y promociones" subtitulo="Descuentos vigentes en paquetes seleccionados" />
      <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
        {!datos?.length ? (
          <Vacio titulo="No hay ofertas vigentes" texto="Vuelve pronto: publicamos promociones cada temporada." />
        ) : (
          <div className="grid gap-6 md:grid-cols-2">
            {datos.map((oferta) => (
              <article key={oferta.id} className="overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
                <div className="relative h-40">
                  <Imagen src={oferta.imagen_url} alt={oferta.titulo} className="h-full w-full" />
                  <span className="absolute left-4 top-4 inline-flex items-center gap-1 rounded-full bg-orange-500 px-3 py-1 text-lg font-extrabold text-white shadow">
                    <BadgePercent className="size-5" /> {oferta.etiqueta}
                  </span>
                </div>
                <div className="p-5">
                  <h2 className="text-xl font-bold text-slate-800">{oferta.titulo}</h2>
                  {oferta.descripcion && <p className="mt-1 text-sm text-slate-500">{oferta.descripcion}</p>}
                  <p className="mt-2 flex items-center gap-1 text-sm text-slate-600">
                    <CalendarClock className="size-4" /> Del {fecha(oferta.fecha_inicio)} al {fecha(oferta.fecha_fin)} · <span className="font-semibold text-orange-600">{cuentaRegresiva(oferta.fecha_fin)}</span>
                  </p>
                  <ul className="mt-4 divide-y divide-slate-100">
                    {oferta.paquetes_detalle.map((p) => (
                      <li key={p.id}>
                        <Link to={`/paquetes/${p.id}`} className="flex items-center justify-between gap-3 py-2 hover:text-teal-700">
                          <span className="font-medium">{p.nombre}</span>
                          <span className="text-right text-sm">
                            <span className="block text-slate-400 line-through">{dinero(p.precio_persona)}</span>
                            <span className="font-bold text-slate-800">{dinero(p.precio_final)}</span>
                          </span>
                        </Link>
                      </li>
                    ))}
                  </ul>
                </div>
              </article>
            ))}
          </div>
        )}
      </EstadoCarga>
    </div>
  );
}
