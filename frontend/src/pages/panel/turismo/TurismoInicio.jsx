import { Building2, ClipboardCheck, FileText, Footprints, Tags, Wallet } from "lucide-react";
import { Link } from "react-router";

import { EstadoCarga, Insignia, Tarjeta, Titulo } from "../../../components/ui";
import { useAuth } from "../../../context/AuthContext";
import { useApi } from "../../../hooks/useApi";
import { CATALOGOS_TURISMO, GRUPOS_TURISMO, RECURSOS_TURISMO } from "./config";

function Indicador({ icono: Icono, titulo, valor }) {
  return (
    <Tarjeta className="flex items-center gap-4">
      <span className="rounded-xl bg-teal-50 p-3 text-teal-700"><Icono className="size-6" /></span>
      <div>
        <p className="text-sm text-slate-500">{titulo}</p>
        <p className="text-2xl font-bold text-slate-800">{valor}</p>
      </div>
    </Tarjeta>
  );
}

/** Inicio del módulo de turismo de naturaleza: indicadores y accesos a cada sección. */
export default function TurismoInicio() {
  const { tienePermiso } = useAuth();
  const gestiona = tienePermiso("turismo.gestionar");
  const { datos, cargando, error, recargar } = useApi(gestiona ? "/turismo/resumen/" : null);
  const porEstado = datos?.recorridos_por_estado || {};
  const totalRecorridos = Object.values(porEstado).reduce((a, b) => a + b, 0);
  const grupos = GRUPOS_TURISMO.map((g) => ({ ...g, claves: g.claves.filter((c) => tienePermiso(RECURSOS_TURISMO[c].permiso)) })).filter((g) => g.claves.length);

  return (
    <div>
      <Titulo titulo="Turismo de naturaleza" subtitulo="Valle del Cauca · Madrevieja Videles (Guacarí): prestadores, recorridos y ficha técnica" />

      {gestiona && (
        <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
          {datos && (
            <>
              <div className="mb-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <Indicador icono={Building2} titulo="Prestadores activos" valor={datos.prestadores_activos} />
                <Indicador icono={Footprints} titulo="Recorridos" valor={totalRecorridos} />
                <Indicador icono={Wallet} titulo="Tarifas registradas" valor={datos.tarifas} />
                <Indicador icono={ClipboardCheck} titulo="Diligenciamientos validados" valor={datos.diligenciamientos_por_estado?.VALIDADO || 0} />
              </div>
              <div className="mb-8 flex flex-wrap gap-2 text-sm">
                {Object.entries(porEstado).map(([estado, total]) => (
                  <Link key={estado} to="/panel/gestion/turismo-recorridos"><Insignia valor={estado} texto={`${estado.toLowerCase()}: ${total}`} /></Link>
                ))}
              </div>
            </>
          )}
        </EstadoCarga>
      )}

      {gestiona && (
        <Tarjeta className="mb-6 flex flex-col gap-3 border-l-4 border-teal-700 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-3">
            <span className="rounded-xl bg-teal-50 p-3 text-teal-700"><FileText className="size-6" /></span>
            <div>
              <h2 className="font-semibold text-slate-800">Formularios oficiales del proyecto</h2>
              <p className="text-sm text-slate-600">Portafolio de servicios FRM-POR-MV-02 y Ficha técnica FT-TN-MV-01, con el mismo formato de Word, diligenciables e imprimibles.</p>
            </div>
          </div>
          <Link to="/panel/turismo/formularios" className="shrink-0 rounded-lg bg-teal-700 px-4 py-2 text-center text-sm font-medium text-white hover:bg-teal-800">Abrir formularios</Link>
        </Tarjeta>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        {grupos.map((g) => (
          <Tarjeta key={g.titulo}>
            <h2 className="mb-3 font-semibold text-slate-800">{g.titulo}</h2>
            <div className="grid gap-2 sm:grid-cols-2">
              {g.claves.map((clave) => {
                const { titulo, icono: Icono } = RECURSOS_TURISMO[clave];
                return (
                  <Link key={clave} to={`/panel/gestion/${clave}`} className="flex items-center gap-2 rounded-lg p-2 text-sm font-medium text-slate-700 ring-1 ring-slate-200 hover:bg-teal-50 hover:text-teal-800">
                    <Icono className="size-4 text-teal-700" /> {titulo}
                  </Link>
                );
              })}
            </div>
          </Tarjeta>
        ))}
        {tienePermiso("turismo.catalogos") && (
          <Tarjeta className="lg:col-span-2">
            <h2 className="mb-3 flex items-center gap-2 font-semibold text-slate-800"><Tags className="size-4 text-teal-700" /> Catálogos (24)</h2>
            <div className="grid gap-1 sm:grid-cols-2 lg:grid-cols-4">
              {CATALOGOS_TURISMO.map(([ruta, titulo]) => (
                <Link key={ruta} to={`/panel/gestion/turismo-cat-${ruta}`} className="rounded-lg px-2 py-1 text-sm text-slate-600 hover:bg-teal-50 hover:text-teal-800">{titulo}</Link>
              ))}
            </div>
          </Tarjeta>
        )}
      </div>
    </div>
  );
}
