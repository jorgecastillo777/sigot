import { Search } from "lucide-react";
import { useState } from "react";
import { useSearchParams } from "react-router";

import { TarjetaDestino } from "../components/Tarjetas";
import { EstadoCarga, Paginacion, Titulo, Vacio } from "../components/ui";
import { useApi } from "../hooks/useApi";

export default function Destinos() {
  const [params, setParams] = useSearchParams();
  const [texto, setTexto] = useState(params.get("search") || "");
  const pagina = Number(params.get("page") || 1);
  const categorias = useApi("/categorias/");
  const filtros = Object.fromEntries(params.entries());
  const { datos, cargando, error, recargar } = useApi("/destinos/", { page_size: 12, ...filtros });

  const cambiar = (cambios) => {
    const nuevos = { ...filtros, page: 1, ...cambios };
    setParams(Object.fromEntries(Object.entries(nuevos).filter(([, v]) => v !== "" && v !== undefined)));
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-10">
      <Titulo titulo="Destinos" subtitulo="Explora los rincones más especiales del Valle del Cauca" />
      <div className="mb-6 flex flex-col gap-3 sm:flex-row">
        <form
          className="relative flex-1"
          onSubmit={(e) => {
            e.preventDefault();
            cambiar({ search: texto.trim() });
          }}
        >
          <Search className="absolute left-3 top-3 size-4 text-slate-400" />
          <input
            value={texto}
            onChange={(e) => setTexto(e.target.value)}
            placeholder="Buscar destino, ciudad o departamento"
            aria-label="Buscar destinos"
            className="w-full rounded-lg border border-slate-300 bg-white py-2.5 pl-9 pr-3 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
          />
        </form>
        <div className="flex flex-wrap gap-2">
          <button onClick={() => cambiar({ categoria: "" })} className={`rounded-full px-4 py-2 text-sm font-medium ${!filtros.categoria ? "bg-teal-700 text-white" : "bg-white text-slate-600 ring-1 ring-slate-300"}`}>
            Todas
          </button>
          {(categorias.datos || []).map((c) => (
            <button
              key={c.id}
              onClick={() => cambiar({ categoria: c.id })}
              className={`rounded-full px-4 py-2 text-sm font-medium ${String(c.id) === filtros.categoria ? "bg-teal-700 text-white" : "bg-white text-slate-600 ring-1 ring-slate-300"}`}
            >
              {c.nombre}
            </button>
          ))}
        </div>
      </div>
      <EstadoCarga cargando={cargando && !datos} error={error} recargar={recargar}>
        {datos?.results?.length === 0 ? (
          <Vacio texto="No encontramos destinos con esos filtros." />
        ) : (
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {datos?.results?.map((d) => (
              <TarjetaDestino key={d.id} destino={d} />
            ))}
          </div>
        )}
        <Paginacion datos={datos} pagina={pagina} onCambiar={(p) => cambiar({ page: p })} />
      </EstadoCarga>
    </div>
  );
}
