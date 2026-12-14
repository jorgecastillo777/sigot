import { BedDouble, Building2, CalendarDays, Check, ChevronDown, Clock, MapPin, MessageCircle, Printer, ShieldCheck, Star, Tag, Users, X } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import { Boton, EstadoCarga, Imagen, Tarjeta } from "../components/ui";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { dinero, duracion, fecha, hora, lineas } from "../utils/formato";

function Lista({ titulo, texto, icono: Icono, color }) {
  const items = lineas(texto);
  if (!items.length) return null;
  return (
    <div>
      <h3 className="mb-2 font-semibold text-slate-800">{titulo}</h3>
      <ul className="space-y-1.5">
        {items.map((item) => (
          <li key={item} className="flex gap-2 text-sm text-slate-600">
            <Icono className={`mt-0.5 size-4 shrink-0 ${color}`} /> {item}
          </li>
        ))}
      </ul>
    </div>
  );
}

function Itinerario({ itinerario }) {
  const [abierto, setAbierto] = useState(1);
  if (!itinerario?.dias?.length) return <p className="text-sm text-slate-500">El operador aún no ha publicado el itinerario detallado.</p>;
  return (
    <div className="space-y-2">
      {itinerario.dias.map((dia) => (
        <div key={dia.id} className="overflow-hidden rounded-xl ring-1 ring-slate-200">
          <button onClick={() => setAbierto(abierto === dia.numero_dia ? null : dia.numero_dia)} className="flex w-full items-center gap-3 bg-white px-4 py-3 text-left hover:bg-slate-50" aria-expanded={abierto === dia.numero_dia}>
            <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-teal-700 text-sm font-bold text-white">{dia.numero_dia}</span>
            <span className="flex-1 font-semibold text-slate-800">{dia.titulo}</span>
            <ChevronDown className={`size-5 text-slate-400 transition ${abierto === dia.numero_dia ? "rotate-180" : ""}`} />
          </button>
          {abierto === dia.numero_dia && (
            <div className="border-t border-slate-100 bg-slate-50 px-4 py-4">
              {dia.descripcion && <p className="mb-3 text-sm text-slate-600">{dia.descripcion}</p>}
              <ol className="relative space-y-4 border-l-2 border-teal-200 pl-5">
                {dia.items.map((item) => (
                  <li key={item.id}>
                    <span className="absolute -left-[7px] mt-1.5 size-3 rounded-full bg-teal-600" />
                    <p className="text-xs font-semibold text-teal-700">
                      {hora(item.hora_inicio)} – {hora(item.hora_fin)} · {duracion(item.duracion_minutos)}
                    </p>
                    <p className="font-medium text-slate-800">{item.titulo}</p>
                    {(item.lugar || item.destino_nombre) && <p className="text-xs text-slate-500">{item.lugar || item.destino_nombre}</p>}
                    {item.descripcion && <p className="text-sm text-slate-600">{item.descripcion}</p>}
                  </li>
                ))}
              </ol>
              {dia.hotel_nombre && (
                <p className="mt-3 flex items-center gap-1 text-sm text-slate-600">
                  <BedDouble className="size-4" /> Noche en {dia.hotel_nombre}
                </p>
              )}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

export default function PaqueteDetalle() {
  const { id } = useParams();
  const { usuario, tienePermiso } = useAuth();
  const navegar = useNavigate();
  const { datos: paquete, cargando, error, recargar } = useApi(`/paquetes/${id}/`);
  const [foto, setFoto] = useState(0);

  const reservar = (salida) => {
    const destino = `/reservar/${salida.id}`;
    if (!usuario) navegar(`/login?siguiente=${encodeURIComponent(destino)}`);
    else navegar(destino);
  };
  const puedeReservar = !usuario || tienePermiso("reservas.crear");

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
        {paquete && (
          <>
            <nav className="mb-4 text-sm text-slate-500">
              <Link to="/paquetes" className="hover:text-teal-700">Paquetes</Link> / <span className="text-slate-700">{paquete.nombre}</span>
            </nav>
            <div className="grid gap-8 lg:grid-cols-[1fr_22rem]">
              <div className="min-w-0 space-y-8">
                <div>
                  <Imagen src={paquete.imagenes?.[foto]?.url || paquete.imagen} alt={paquete.nombre} className="h-72 w-full rounded-2xl sm:h-96" />
                  {paquete.imagenes?.length > 1 && (
                    <div className="mt-3 flex gap-2 overflow-x-auto">
                      {paquete.imagenes.map((img, i) => (
                        <button key={img.id} onClick={() => setFoto(i)} className={`shrink-0 overflow-hidden rounded-lg ring-2 ${i === foto ? "ring-teal-600" : "ring-transparent"}`} aria-label={`Ver imagen ${i + 1}`}>
                          <img src={img.url} alt="" className="h-16 w-24 object-cover" />
                        </button>
                      ))}
                    </div>
                  )}
                </div>
                <div>
                  <div className="flex flex-wrap gap-2">
                    {paquete.destinos.map((d) => (
                      <Link key={d.id} to={`/destinos/${d.id}`} className="inline-flex items-center gap-1 rounded-full bg-teal-50 px-3 py-1 text-sm font-medium text-teal-800 hover:bg-teal-100">
                        <MapPin className="size-3.5" /> {d.nombre}
                      </Link>
                    ))}
                  </div>
                  <h1 className="mt-3 text-3xl font-extrabold text-slate-800 sm:text-4xl">{paquete.nombre}</h1>
                  <div className="mt-3 flex flex-wrap gap-4 text-sm text-slate-600">
                    <span className="flex items-center gap-1"><Clock className="size-4" /> {paquete.duracion_dias} días / {paquete.noches} noches</span>
                    <span className="flex items-center gap-1"><Building2 className="size-4" /> {paquete.operador.razon_social}</span>
                    {paquete.personas_minimas > 1 && <span className="flex items-center gap-1"><Users className="size-4" /> Mínimo {paquete.personas_minimas} personas</span>}
                  </div>
                  <p className="mt-5 whitespace-pre-line leading-relaxed text-slate-700">{paquete.descripcion}</p>
                </div>

                <div className="grid gap-6 sm:grid-cols-2">
                  <Lista titulo="Incluye" texto={paquete.incluye} icono={Check} color="text-emerald-600" />
                  <Lista titulo="No incluye" texto={paquete.no_incluye} icono={X} color="text-red-500" />
                </div>

                <section>
                  <div className="mb-3 flex items-center justify-between gap-2">
                    <h2 className="text-xl font-bold text-slate-800">Itinerario día a día</h2>
                    {paquete.itinerario?.dias?.length > 0 && (
                      <button type="button" onClick={() => window.print()} className="inline-flex items-center gap-1 rounded-lg px-3 py-1.5 text-sm font-medium text-teal-700 ring-1 ring-teal-200 hover:bg-teal-50 print:hidden">
                        <Printer className="size-4" /> Imprimir
                      </button>
                    )}
                  </div>
                  <Itinerario itinerario={paquete.itinerario} />
                </section>

                {paquete.hoteles?.length > 0 && (
                  <section>
                    <h2 className="mb-3 text-xl font-bold text-slate-800">Alojamiento</h2>
                    <div className="grid gap-3 sm:grid-cols-2">
                      {paquete.hoteles.map(({ hotel, noches, tipo_habitacion_display }) => (
                        <div key={hotel.id} className="flex gap-3 rounded-xl bg-white p-3 ring-1 ring-slate-200">
                          <Imagen src={hotel.imagen_url} alt={hotel.nombre} className="size-20 shrink-0 rounded-lg" />
                          <div>
                            <p className="font-semibold text-slate-800">{hotel.nombre}</p>
                            <p className="flex text-orange-400" aria-label={`${hotel.estrellas} estrellas`}>
                              {Array.from({ length: hotel.estrellas }, (_, i) => <Star key={i} className="size-3.5 fill-current" />)}
                            </p>
                            <p className="text-xs text-slate-500">{noches} noche(s) · Habitación {tipo_habitacion_display?.toLowerCase()} · {hotel.destino_nombre}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </section>
                )}

                {paquete.actividades?.length > 0 && (
                  <section>
                    <h2 className="mb-3 text-xl font-bold text-slate-800">Actividades incluidas</h2>
                    <div className="grid gap-3 sm:grid-cols-2">
                      {paquete.actividades.map((a) => (
                        <div key={a.id} className="rounded-xl bg-white p-4 ring-1 ring-slate-200">
                          <p className="text-xs font-semibold uppercase text-orange-500">{a.tipo_display}</p>
                          <p className="font-semibold text-slate-800">{a.nombre}</p>
                          <p className="text-sm text-slate-500">{duracion(a.duracion_minutos)}</p>
                        </div>
                      ))}
                    </div>
                  </section>
                )}

                {paquete.seguros?.length > 0 && (
                  <section>
                    <h2 className="mb-3 text-xl font-bold text-slate-800">Seguros de viaje disponibles</h2>
                    <div className="grid gap-3 sm:grid-cols-2">
                      {paquete.seguros.map((s) => (
                        <div key={s.id} className="rounded-xl bg-white p-4 ring-1 ring-slate-200">
                          <p className="flex items-center gap-2 font-semibold text-slate-800"><ShieldCheck className="size-4 text-teal-700" /> {s.nombre}</p>
                          <p className="text-xs text-slate-500">{s.aseguradora}</p>
                          <p className="mt-1 text-sm text-slate-600">{s.cobertura}</p>
                          <p className="mt-2 text-sm font-semibold text-teal-800">{dinero(s.costo)} {s.tipo_cobro_display?.toLowerCase()}</p>
                        </div>
                      ))}
                    </div>
                  </section>
                )}
                {paquete.recomendaciones && (
                  <section>
                    <h2 className="mb-2 text-xl font-bold text-slate-800">Recomendaciones</h2>
                    <p className="whitespace-pre-line text-slate-600">{paquete.recomendaciones}</p>
                  </section>
                )}
              </div>

              <aside className="space-y-4 lg:sticky lg:top-20 lg:h-fit">
                <Tarjeta>
                  {paquete.oferta && Number(paquete.descuento_persona) > 0 && (
                    <p className="mb-2 inline-flex items-center gap-1 rounded-full bg-orange-100 px-3 py-1 text-sm font-semibold text-orange-700">
                      <Tag className="size-3.5" /> {paquete.oferta.titulo}
                    </p>
                  )}
                  {Number(paquete.descuento_persona) > 0 && <p className="text-slate-400 line-through">{dinero(paquete.precio_persona)}</p>}
                  <p className="text-3xl font-extrabold text-slate-800">{dinero(paquete.precio_final)}</p>
                  <p className="text-sm text-slate-500">por persona · el total se calcula al reservar</p>

                  <h3 className="mb-2 mt-5 flex items-center gap-2 font-semibold text-slate-800"><CalendarDays className="size-4" /> Próximas salidas</h3>
                  {paquete.salidas?.length ? (
                    <ul className="space-y-2">
                      {paquete.salidas.map((s) => (
                        <li key={s.id} className="flex items-center justify-between gap-2 rounded-lg bg-slate-50 p-3">
                          <div>
                            <p className="text-sm font-semibold text-slate-800">{fecha(s.fecha_salida)}</p>
                            <p className={`text-xs ${s.cupos_disponibles > 0 ? "text-slate-500" : "text-red-600"}`}>
                              {s.cupos_disponibles > 0 ? `${s.cupos_disponibles} cupos disponibles` : "Agotada"}
                            </p>
                          </div>
                          {puedeReservar && (
                            <Boton tamano="sm" variante="acento" disabled={!s.reservable} onClick={() => reservar(s)}>
                              Reservar
                            </Boton>
                          )}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-sm text-slate-500">No hay salidas programadas por ahora. Escríbele al operador.</p>
                  )}
                  {usuario && !puedeReservar && <p className="mt-3 text-xs text-slate-500">Las reservas de clientes se registran desde el panel de reservas.</p>}
                </Tarjeta>
                {paquete.whatsapp_url && (
                  <a href={paquete.whatsapp_url} target="_blank" rel="noreferrer" className="flex items-center justify-center gap-2 rounded-xl bg-emerald-500 px-4 py-3 font-semibold text-white hover:bg-emerald-600">
                    <MessageCircle className="size-5" /> Preguntar por WhatsApp
                  </a>
                )}
              </aside>
            </div>
          </>
        )}
      </EstadoCarga>
    </div>
  );
}
