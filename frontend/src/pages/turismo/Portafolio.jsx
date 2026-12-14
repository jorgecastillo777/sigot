import { Clock, Leaf, MapPin, Mountain, Search, Users } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";

import { Boton, EstadoCarga, Paginacion, Vacio } from "../../components/ui";
import { useApi } from "../../hooks/useApi";
import { dinero, duracion } from "../../utils/formato";

const ORDENES = [
  ["nombre", "Nombre (A-Z)"],
  ["tarifa_desde_cop", "Menor precio"],
  ["-tarifa_desde_cop", "Mayor precio"],
  ["duracion_minutos", "Más cortos"],
];

/** Portafolio público de recorridos de turismo de naturaleza (vista vw_portafolio_recorrido). */
export default function Portafolio() {
  const [pagina, setPagina] = useState(1);
  const [texto, setTexto] = useState("");
  const [busqueda, setBusqueda] = useState("");
  const [orden, setOrden] = useState("nombre");
  const { datos, cargando, error, recargar } = useApi("/turismo/portafolio/", {
    page: pagina, ordering: orden, ...(busqueda ? { search: busqueda } : {}),
  });
  const recorridos = datos?.results || [];

  return (
    <div>
      <section className="bg-gradient-to-br from-emerald-800 to-teal-700 px-4 py-14 text-white">
        <div className="mx-auto max-w-7xl">
          <p className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-emerald-200"><Leaf className="size-4" /> Turismo de naturaleza</p>
          <h1 className="mt-2 text-3xl font-extrabold md:text-4xl">Recorridos en la Madrevieja Videles</h1>
          <p className="mt-2 max-w-2xl text-emerald-50">Experiencias guiadas por prestadores locales: avistamiento de aves, senderos interpretativos y navegación artesanal.</p>
          <form
            className="mt-6 flex max-w-xl gap-2"
            onSubmit={(e) => {
              e.preventDefault();
              setPagina(1);
              setBusqueda(texto.trim());
            }}
          >
            <div className="relative flex-1">
              <Search className="absolute left-3 top-3 size-4 text-slate-400" />
              <input
                value={texto}
                onChange={(e) => setTexto(e.target.value)}
                maxLength={80}
                placeholder="Buscar por recorrido, prestador o modalidad"
                aria-label="Buscar recorridos"
                className="w-full rounded-lg bg-white py-2.5 pl-9 pr-3 text-slate-800 outline-none ring-2 ring-transparent focus:ring-emerald-300"
              />
            </div>
            <Boton type="submit" variante="acento">Buscar</Boton>
          </form>
        </div>
      </section>

      <div className="mx-auto max-w-7xl px-4 py-10">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
          <p className="text-sm text-slate-500">{datos ? `${datos.count} recorrido${datos.count === 1 ? "" : "s"} disponible${datos.count === 1 ? "" : "s"}` : ""}</p>
          <label className="flex items-center gap-2 text-sm text-slate-600">
            Ordenar por
            <select value={orden} onChange={(e) => { setOrden(e.target.value); setPagina(1); }} className="rounded-lg border border-slate-300 px-2 py-1.5">
              {ORDENES.map(([valor, nombre]) => <option key={valor} value={valor}>{nombre}</option>)}
            </select>
          </label>
        </div>
        <EstadoCarga cargando={cargando && !datos} error={error} recargar={recargar}>
          {recorridos.length === 0 ? (
            <Vacio titulo={busqueda ? "Sin resultados" : "Aún no hay recorridos publicados"} texto={busqueda ? "Pruebe con otra búsqueda." : "Vuelva pronto: los prestadores están preparando sus experiencias."} />
          ) : (
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {recorridos.map((r) => (
                <Link key={r.id_recorrido} to={`/turismo/${r.id_recorrido}`} className="group flex flex-col rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200 transition hover:-translate-y-0.5 hover:shadow-md">
                  <span className="mb-2 w-fit rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-800">{r.modalidad}</span>
                  <h2 className="text-lg font-bold text-slate-800 group-hover:text-teal-700">{r.nombre}</h2>
                  {r.eslogan && <p className="mt-1 text-sm italic text-slate-500">{r.eslogan}</p>}
                  <ul className="mt-3 space-y-1 text-sm text-slate-600">
                    <li className="flex items-center gap-2"><MapPin className="size-4 text-teal-600" /> {r.prestador_lider}</li>
                    {r.duracion_minutos && <li className="flex items-center gap-2"><Clock className="size-4 text-teal-600" /> {duracion(r.duracion_minutos)}</li>}
                    {r.nivel_dificultad && <li className="flex items-center gap-2"><Mountain className="size-4 text-teal-600" /> {r.nivel_dificultad}</li>}
                    {r.cantidad_maxima_visitantes && <li className="flex items-center gap-2"><Users className="size-4 text-teal-600" /> {r.cantidad_minima_visitantes || 1} a {r.cantidad_maxima_visitantes} visitantes</li>}
                  </ul>
                  <p className="mt-auto pt-4 text-sm text-slate-500">
                    {r.tarifa_desde_cop ? <>Desde <span className="text-xl font-extrabold text-slate-800">{dinero(r.tarifa_desde_cop)}</span> / persona</> : "Tarifa por confirmar"}
                  </p>
                </Link>
              ))}
            </div>
          )}
          <Paginacion datos={datos} pagina={pagina} onCambiar={setPagina} />
        </EstadoCarga>
      </div>
    </div>
  );
}
