import { ArrowRight, BadgePercent, CreditCard, Headset, MapPinned, Search, ShieldCheck } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router";

import { TarjetaDestino, TarjetaPaquete } from "../components/Tarjetas";
import { Cargando, Imagen } from "../components/ui";
import { useApi } from "../hooks/useApi";
import { cuentaRegresiva, fecha } from "../utils/formato";

function Seccion({ titulo, subtitulo, enlace, children }) {
  return (
    <section className="mx-auto max-w-7xl px-4 py-12">
      <div className="mb-6 flex items-end justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 sm:text-3xl">{titulo}</h2>
          {subtitulo && <p className="mt-1 text-slate-500">{subtitulo}</p>}
        </div>
        {enlace && (
          <Link to={enlace} className="hidden items-center gap-1 text-sm font-semibold text-teal-700 hover:underline sm:inline-flex">
            Ver todos <ArrowRight className="size-4" />
          </Link>
        )}
      </div>
      {children}
    </section>
  );
}

export default function Inicio() {
  const [busqueda, setBusqueda] = useState("");
  const navegar = useNavigate();
  const paquetes = useApi("/paquetes/destacados/");
  const destinos = useApi("/destinos/", { destacado: true, page_size: 6 });
  const ofertas = useApi("/ofertas/vigentes/");

  const buscar = (e) => {
    e.preventDefault();
    navegar(busqueda.trim() ? `/paquetes?search=${encodeURIComponent(busqueda.trim())}` : "/paquetes");
  };

  return (
    <>
      <section className="relative isolate overflow-hidden">
        <Imagen src="https://picsum.photos/seed/sigot-colombia-portada/1600/900" alt="" className="absolute inset-0 -z-10 h-full w-full" />
        <div className="absolute inset-0 -z-10 bg-gradient-to-r from-slate-900/85 via-teal-900/60 to-slate-900/30" />
        <div className="mx-auto max-w-7xl px-4 py-24 sm:py-32">
          <p className="mb-3 inline-block rounded-full bg-white/15 px-3 py-1 text-sm font-medium text-white backdrop-blur">Operadores turísticos verificados del Valle del Cauca</p>
          <h1 className="max-w-2xl text-4xl font-extrabold leading-tight text-white sm:text-6xl">
            Descubre la Belleza del  <span className="text-orange-400"> Valle del cauca</span>
          </h1>
          <p className="mt-4 max-w-xl text-lg text-white/85">Paquetes con hoteles, actividades e itinerario día a día. Reserva en minutos y paga en línea de forma segura.</p>
          <form onSubmit={buscar} className="mt-8 flex max-w-xl flex-col gap-2 rounded-2xl bg-white p-2 shadow-xl sm:flex-row">
            <div className="flex flex-1 items-center gap-2 px-3">
              <Search className="size-5 text-slate-400" />
              <input
                value={busqueda}
                onChange={(e) => setBusqueda(e.target.value)}
                placeholder="¿A dónde quieres ir? Ej: Cali, Calima, ballenas, café..."
                aria-label="Buscar paquetes"
                className="w-full py-2 outline-none"
              />
            </div>
            <button className="rounded-xl bg-orange-500 px-6 py-3 font-semibold text-white hover:bg-orange-600">Buscar paquetes</button>
          </form>
        </div>
      </section>

      {ofertas.datos?.length > 0 && (
        <Seccion titulo="Ofertas vigentes" subtitulo="Promociones por tiempo limitado" enlace="/ofertas">
          <div className="grid gap-4 md:grid-cols-3">
            {ofertas.datos.slice(0, 3).map((oferta) => (
              <Link key={oferta.id} to={oferta.paquetes_detalle?.[0] ? `/paquetes/${oferta.paquetes_detalle[0].id}` : "/ofertas"} className="group relative h-44 overflow-hidden rounded-2xl shadow-sm">
                <Imagen src={oferta.imagen_url} alt={oferta.titulo} className="absolute inset-0 h-full w-full transition group-hover:scale-105" />
                <div className="absolute inset-0 bg-gradient-to-r from-orange-600/90 to-orange-500/40" />
                <div className="relative flex h-full flex-col justify-between p-5 text-white">
                  <span className="flex w-fit items-center gap-1 rounded-full bg-white/20 px-3 py-1 text-2xl font-extrabold">
                    <BadgePercent className="size-6" /> {oferta.etiqueta}
                  </span>
                  <div>
                    <h3 className="text-lg font-bold">{oferta.titulo}</h3>
                    <p className="text-sm text-white/85">Hasta el {fecha(oferta.fecha_fin)} · <span className="font-semibold">{cuentaRegresiva(oferta.fecha_fin)}</span></p>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </Seccion>
      )}

      <Seccion titulo="Paquetes destacados" subtitulo="Los favoritos de nuestros viajeros" enlace="/paquetes">
        {paquetes.cargando ? (
          <Cargando />
        ) : (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {(paquetes.datos || []).map((p) => (
              <TarjetaPaquete key={p.id} paquete={p} />
            ))}
          </div>
        )}
      </Seccion>

      <Seccion titulo="Destinos que enamoran" subtitulo="Playa, montaña, cultura y naturaleza" enlace="/destinos">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {(destinos.datos?.results || []).map((d) => (
            <TarjetaDestino key={d.id} destino={d} />
          ))}
        </div>
      </Seccion>

      <section className="bg-white py-14">
        <div className="mx-auto grid max-w-7xl gap-6 px-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            [MapPinned, "Itinerarios claros", "Cada paquete muestra hoteles, actividades y horarios día a día."],
            [CreditCard, "Pago en línea", "Tarjeta, PSE o Nequi a través de una pasarela segura."],
            [ShieldCheck, "Viaja asegurado", "Agrega un seguro de viaje a cada viajero al reservar."],
            [Headset, "Asesoría por WhatsApp", "Escribe al operador directamente desde cada paquete o reserva."],
          ].map(([Icono, titulo, texto]) => (
            <div key={titulo} className="rounded-2xl bg-slate-50 p-6">
              <Icono className="mb-3 size-8 text-teal-700" />
              <h3 className="font-bold text-slate-800">{titulo}</h3>
              <p className="mt-1 text-sm text-slate-500">{texto}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-12">
        <div className="flex flex-col items-start justify-between gap-6 rounded-3xl bg-gradient-to-r from-teal-700 to-cyan-800 p-8 text-white sm:flex-row sm:items-center sm:p-12">
          <div>
            <h2 className="text-2xl font-bold sm:text-3xl">¿Tienes una agencia u operador turístico?</h2>
            <p className="mt-2 max-w-xl text-white/85">Publica tus paquetes, gestiona reservas y cotizaciones, y consulta reportes de ventas desde un solo lugar.</p>
          </div>
          <Link to="/registro?tipo=OPERADOR" className="shrink-0 rounded-xl bg-orange-500 px-6 py-3 font-semibold hover:bg-orange-600">
            Registrar mi empresa
          </Link>
        </div>
      </section>
    </>
  );
}
