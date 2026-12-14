import { Plus, Search } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";

import { Campo, EstadoCarga, Insignia, Paginacion, Titulo, Vacio } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useApi } from "../../hooks/useApi";
import { dinero, fecha } from "../../utils/formato";

const ESTADOS = [["", "Todos los estados"], ["PENDIENTE", "Pendiente"], ["CONFIRMADA", "Confirmada"], ["PAGADA", "Pagada"], ["COMPLETADA", "Completada"], ["CANCELADA", "Cancelada"]];

export default function Reservas() {
  const { esCliente, tienePermiso } = useAuth();
  const [filtros, setFiltros] = useState({ estado: "", search: "", page: 1 });
  const [texto, setTexto] = useState("");
  const params = Object.fromEntries(Object.entries({ ...filtros, page_size: 15, ordering: "-creado" }).filter(([, v]) => v !== ""));
  const { datos, cargando, error, recargar } = useApi("/reservas/", params);

  return (
    <div>
      <Titulo titulo={esCliente ? "Mis reservas" : "Reservas"} subtitulo={esCliente ? "Historial y estado de tus viajes" : "Reservas de los paquetes que gestionas"}>
        {esCliente && <Link to="/paquetes" className="rounded-lg bg-orange-500 px-4 py-2 font-medium text-white hover:bg-orange-600">Nueva reserva</Link>}
        {!esCliente && tienePermiso("reservas.gestionar") && (
          <Link to="/panel/reservas/nueva" className="inline-flex items-center gap-2 rounded-lg bg-teal-700 px-4 py-2 font-medium text-white hover:bg-teal-800"><Plus className="size-4" /> Nueva reserva</Link>
        )}
      </Titulo>
      <div className="mb-4 flex flex-col gap-2 sm:flex-row">
        <form
          className="relative flex-1"
          onSubmit={(e) => {
            e.preventDefault();
            setFiltros({ ...filtros, search: texto.trim(), page: 1 });
          }}
        >
          <Search className="absolute left-3 top-3 size-4 text-slate-400" />
          <input value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Buscar por código, cliente o paquete" aria-label="Buscar reservas" className="w-full rounded-lg border border-slate-300 bg-white py-2.5 pl-9 pr-3 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
        </form>
        <Campo como="select" aria-label="Filtrar por estado" value={filtros.estado} onChange={(e) => setFiltros({ ...filtros, estado: e.target.value, page: 1 })}>
          {ESTADOS.map(([valor, texto_]) => <option key={valor} value={valor}>{texto_}</option>)}
        </Campo>
      </div>
      <EstadoCarga cargando={cargando && !datos} error={error} recargar={recargar}>
        {datos?.results?.length === 0 ? (
          <Vacio titulo="No hay reservas" texto={filtros.estado || filtros.search ? "Pruebe con otros filtros." : "Cuando se registren reservas aparecerán aquí."} />
        ) : (
          <div className="overflow-x-auto rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-4 py-3">Código</th>
                  {!esCliente && <th className="px-4 py-3">Cliente</th>}
                  <th className="px-4 py-3">Paquete</th>
                  <th className="px-4 py-3">Salida</th>
                  <th className="px-4 py-3">Personas</th>
                  <th className="px-4 py-3">Total</th>
                  <th className="px-4 py-3">Estado</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {datos?.results?.map((r) => (
                  <tr key={r.id} className="hover:bg-slate-50">
                    <td className="whitespace-nowrap px-4 py-3"><Link to={`/panel/reservas/${r.id}`} className="font-semibold text-teal-700 hover:underline">{r.codigo}</Link></td>
                    {!esCliente && <td className="px-4 py-3">{r.cliente_nombre}</td>}
                    <td className="px-4 py-3">{r.paquete_nombre}</td>
                    <td className="whitespace-nowrap px-4 py-3">{fecha(r.fecha_salida)}</td>
                    <td className="px-4 py-3">{r.num_personas} {r.tipo === "GRUPAL" && <span className="text-xs text-slate-500">(grupal)</span>}</td>
                    <td className="whitespace-nowrap px-4 py-3 font-medium">{dinero(r.total)}</td>
                    <td className="px-4 py-3"><Insignia valor={r.estado} texto={r.estado_display} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Paginacion datos={datos} pagina={filtros.page} onCambiar={(page) => setFiltros({ ...filtros, page })} />
      </EstadoCarga>
    </div>
  );
}
