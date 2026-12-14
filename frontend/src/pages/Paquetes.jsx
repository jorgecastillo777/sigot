import { SlidersHorizontal } from "lucide-react";
import { useState } from "react";
import { useSearchParams } from "react-router";

import { TarjetaPaquete } from "../components/Tarjetas";
import { Boton, Campo, Casilla, EstadoCarga, Paginacion, Titulo, Vacio } from "../components/ui";
import { useApi } from "../hooks/useApi";

const ORDENES = [
  ["", "Más recientes"],
  ["precio_persona", "Menor precio"],
  ["-precio_persona", "Mayor precio"],
  ["duracion_dias", "Menor duración"],
];

export default function Paquetes() {
  const [params, setParams] = useSearchParams();
  const filtros = Object.fromEntries(params.entries());
  const [borrador, setBorrador] = useState(filtros);
  const [verFiltros, setVerFiltros] = useState(false);
  const pagina = Number(filtros.page || 1);
  const destinos = useApi("/destinos/", { page_size: 100, ordering: "nombre" });
  const categorias = useApi("/categorias/");
  const { datos, cargando, error, recargar } = useApi("/paquetes/", { page_size: 12, ...filtros });
  const errorPrecio = borrador.precio_min && borrador.precio_max && Number(borrador.precio_min) > Number(borrador.precio_max) ? "El mínimo no puede superar el máximo." : null;

  const aplicar = (cambios = borrador) => {
    if (errorPrecio) return;
    const nuevos = { ...cambios, page: 1 };
    setParams(Object.fromEntries(Object.entries(nuevos).filter(([, v]) => v !== "" && v !== undefined && v !== false)));
    setVerFiltros(false);
  };
  const asignar = (e) => setBorrador({ ...borrador, [e.target.name]: e.target.type === "checkbox" ? (e.target.checked ? "true" : "") : e.target.value });

  return (
    <div className="mx-auto max-w-7xl px-4 py-10">
      <Titulo titulo="Paquetes turísticos" subtitulo={datos ? `${datos.count} paquete(s) disponibles` : "Encuentra tu próximo viaje"}>
        <Boton variante="secundario" className="lg:hidden" onClick={() => setVerFiltros(!verFiltros)}>
          <SlidersHorizontal className="size-4" /> Filtros
        </Boton>
        <Campo como="select" aria-label="Ordenar" value={filtros.ordering || ""} onChange={(e) => aplicar({ ...filtros, ordering: e.target.value })}>
          {ORDENES.map(([valor, texto]) => <option key={valor} value={valor}>{texto}</option>)}
        </Campo>
      </Titulo>
      <div className="grid gap-6 lg:grid-cols-[17rem_1fr]">
        <form
          noValidate
          onSubmit={(e) => {
            e.preventDefault();
            aplicar();
          }}
          className={`${verFiltros ? "block" : "hidden"} h-fit space-y-4 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200 lg:sticky lg:top-20 lg:block`}
        >
          <Campo name="search" etiqueta="Buscar" placeholder="Nombre, destino..." value={borrador.search || ""} onChange={asignar} />
          <Campo como="select" name="destino" etiqueta="Destino" value={borrador.destino || ""} onChange={asignar}>
            <option value="">Todos</option>
            {(destinos.datos?.results || []).map((d) => <option key={d.id} value={d.id}>{d.nombre}</option>)}
          </Campo>
          <Campo como="select" name="categoria" etiqueta="Tipo de viaje" value={borrador.categoria || ""} onChange={asignar}>
            <option value="">Todos</option>
            {(categorias.datos || []).map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
          </Campo>
          <div className="grid grid-cols-2 gap-2">
            <Campo type="number" min={0} step={50000} name="precio_min" etiqueta="Precio mín." value={borrador.precio_min || ""} onChange={asignar} />
            <Campo type="number" min={0} step={50000} name="precio_max" etiqueta="Precio máx." value={borrador.precio_max || ""} onChange={asignar} />
          </div>
          {errorPrecio && <p className="text-sm text-red-600">{errorPrecio}</p>}
          <Campo como="select" name="duracion_max" etiqueta="Duración" value={borrador.duracion_max || ""} onChange={asignar}>
            <option value="">Cualquiera</option>
            <option value="3">Hasta 3 días</option>
            <option value="5">Hasta 5 días</option>
            <option value="8">Hasta 8 días</option>
          </Campo>
          <Campo type="date" name="fecha_desde" etiqueta="Salidas desde" value={borrador.fecha_desde || ""} onChange={asignar} />
          <Casilla name="con_oferta" etiqueta="Solo paquetes en oferta" checked={borrador.con_oferta === "true"} onChange={asignar} />
          <div className="flex gap-2">
            <Boton type="submit" className="flex-1">Aplicar</Boton>
            <Boton
              variante="secundario"
              onClick={() => {
                setBorrador({});
                aplicar({});
              }}
            >
              Limpiar
            </Boton>
          </div>
        </form>
        <div>
          <EstadoCarga cargando={cargando && !datos} error={error} recargar={recargar}>
            {datos?.results?.length === 0 ? (
              <Vacio texto="No hay paquetes con esos filtros. Prueba ampliando el rango de precio o la duración." />
            ) : (
              <div className={`grid gap-6 sm:grid-cols-2 xl:grid-cols-3 ${cargando ? "opacity-60" : ""}`}>
                {datos?.results?.map((p) => <TarjetaPaquete key={p.id} paquete={p} />)}
              </div>
            )}
            <Paginacion datos={datos} pagina={pagina} onCambiar={(p) => setParams({ ...filtros, page: p })} />
          </EstadoCarga>
        </div>
      </div>
    </div>
  );
}
