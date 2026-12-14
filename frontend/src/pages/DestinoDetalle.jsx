import { CalendarHeart, CloudSun, MapPin } from "lucide-react";
import { useState } from "react";
import { Link, useParams } from "react-router";

import { TarjetaPaquete } from "../components/Tarjetas";
import { EstadoCarga, Imagen, Vacio } from "../components/ui";
import { useApi } from "../hooks/useApi";

export default function DestinoDetalle() {
  const { id } = useParams();
  const { datos: destino, cargando, error, recargar } = useApi(`/destinos/${id}/`);
  const paquetes = useApi("/paquetes/", { destino: id, page_size: 8 });
  const [foto, setFoto] = useState(0);
  const imagenes = destino?.imagenes?.length ? destino.imagenes : destino?.imagen ? [{ id: 0, url: destino.imagen }] : [];

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
        {destino && (
          <>
            <nav className="mb-4 text-sm text-slate-500">
              <Link to="/destinos" className="hover:text-teal-700">Destinos</Link> / <span className="text-slate-700">{destino.nombre}</span>
            </nav>
            <div className="grid gap-8 lg:grid-cols-2">
              <div>
                <Imagen src={imagenes[foto]?.url} alt={destino.nombre} className="h-80 w-full rounded-2xl" />
                {imagenes.length > 1 && (
                  <div className="mt-3 flex gap-2">
                    {imagenes.map((img, i) => (
                      <button key={img.id} onClick={() => setFoto(i)} className={`overflow-hidden rounded-lg ring-2 ${i === foto ? "ring-teal-600" : "ring-transparent"}`} aria-label={`Ver imagen ${i + 1}`}>
                        <img src={img.url} alt="" className="h-16 w-24 object-cover" />
                      </button>
                    ))}
                  </div>
                )}
              </div>
              <div>
                <p className="text-sm font-semibold text-teal-700">{destino.categoria_nombre}</p>
                <h1 className="mt-1 text-3xl font-extrabold text-slate-800 sm:text-4xl">{destino.nombre}</h1>
                <p className="mt-2 flex items-center gap-1 text-slate-500">
                  <MapPin className="size-4" /> {destino.ciudad}, {destino.departamento}, {destino.pais}
                </p>
                <p className="mt-5 whitespace-pre-line leading-relaxed text-slate-700">{destino.descripcion}</p>
                <div className="mt-6 grid gap-3 sm:grid-cols-2">
                  {destino.clima && (
                    <div className="flex items-center gap-3 rounded-xl bg-white p-4 ring-1 ring-slate-200">
                      <CloudSun className="size-6 text-orange-500" />
                      <div><p className="text-xs text-slate-500">Clima</p><p className="font-semibold">{destino.clima}</p></div>
                    </div>
                  )}
                  {destino.mejor_epoca && (
                    <div className="flex items-center gap-3 rounded-xl bg-white p-4 ring-1 ring-slate-200">
                      <CalendarHeart className="size-6 text-orange-500" />
                      <div><p className="text-xs text-slate-500">Mejor época</p><p className="font-semibold">{destino.mejor_epoca}</p></div>
                    </div>
                  )}
                </div>
                {destino.latitud && destino.longitud && (
                  <iframe
                    title={`Mapa de ${destino.nombre}`}
                    loading="lazy"
                    className="mt-4 h-56 w-full rounded-xl ring-1 ring-slate-200"
                    src={`https://www.openstreetmap.org/export/embed.html?bbox=${Number(destino.longitud) - 0.05},${Number(destino.latitud) - 0.03},${Number(destino.longitud) + 0.05},${Number(destino.latitud) + 0.03}&layer=mapnik&marker=${destino.latitud},${destino.longitud}`}
                  />
                )}
                {destino.latitud && destino.longitud && (
                  <a
                    href={`https://www.google.com/maps?q=${destino.latitud},${destino.longitud}`}
                    target="_blank"
                    rel="noreferrer"
                    className="mt-4 inline-flex items-center gap-1 text-sm font-semibold text-teal-700 hover:underline"
                  >
                    <MapPin className="size-4" /> Abrir en Google Maps
                  </a>
                )}
              </div>
            </div>
            <h2 className="mb-4 mt-12 text-2xl font-bold text-slate-800">Paquetes a {destino.nombre}</h2>
            {paquetes.datos?.results?.length ? (
              <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
                {paquetes.datos.results.map((p) => (
                  <TarjetaPaquete key={p.id} paquete={p} />
                ))}
              </div>
            ) : (
              !paquetes.cargando && <Vacio titulo="Aún no hay paquetes para este destino" texto="Explora otros destinos del Valle del Cauca mientras los operadores publican nuevas salidas." />
            )}
          </>
        )}
      </EstadoCarga>
    </div>
  );
}
