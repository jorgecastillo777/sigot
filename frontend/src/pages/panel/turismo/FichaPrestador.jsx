import { ArrowLeft } from "lucide-react";
import { Link, useParams } from "react-router";

import { EstadoCarga, Insignia, Tarjeta } from "../../../components/ui";
import { useApi } from "../../../hooks/useApi";
import { RELACIONES_PRESTADOR } from "./config";
import EditorRelacion from "./EditorRelacion";

/** Prestador turístico: datos, canales, recorridos que lidera y sus relaciones (respaldos, oferta, fotos). */
export default function FichaPrestador() {
  const { id } = useParams();
  const base = `/turismo/prestadores/${id}`;
  const prestador = useApi(`${base}/`);
  const canales = useApi("/turismo/canales-contacto/", { prestador: id, page_size: 50 });
  const recorridos = useApi("/turismo/recorridos/", { prestador_lider: id, page_size: 50 });
  const p = prestador.datos;

  return (
    <div>
      <Link to="/panel/gestion/turismo-prestadores" className="mb-4 inline-flex items-center gap-1 text-sm font-medium text-teal-700 hover:underline">
        <ArrowLeft className="size-4" /> Volver a prestadores
      </Link>
      <EstadoCarga cargando={prestador.cargando && !p} error={prestador.error} recargar={prestador.recargar}>
        {p && (
          <>
            <div className="mb-6">
              <p className="text-sm text-slate-500">Prestador de servicios turísticos {p.numero_registro ? `· Registro Nacional de Turismo: ${p.numero_registro}` : ""}</p>
              <h1 className="text-2xl font-bold text-slate-800">{p.nombre_comercial}</h1>
              <div className="mt-2 flex items-center gap-2 text-sm text-slate-500">
                <Insignia valor={p.esta_activo ? "APROBADO" : "INACTIVO"} texto={p.esta_activo ? "Activo" : "Inactivo"} />
                {p.municipio_nombre}
              </div>
              {p.propuesta_valor && <p className="mt-3 max-w-3xl text-slate-600">{p.propuesta_valor}</p>}
              <Link to={`/panel/turismo/formularios/portafolio?prestador=${p.id}`} className="mt-3 inline-block text-sm font-medium text-teal-700 hover:underline">
                Diligenciar el formulario de portafolio FRM-POR-MV-02 para un nuevo recorrido →
              </Link>
            </div>

            <div className="mb-6 grid gap-4 md:grid-cols-2">
              <Tarjeta>
                <div className="mb-2 flex items-center justify-between">
                  <h3 className="font-semibold text-slate-800">Canales de contacto</h3>
                  <Link to={`/panel/gestion/turismo-canales?prestador=${id}`} className="text-sm font-medium text-teal-700 hover:underline">Gestionar</Link>
                </div>
                <ul className="space-y-1 text-sm text-slate-600">
                  {(canales.datos?.results || []).map((c) => (
                    <li key={c.id}>{c.tipo_nombre}: <span className="font-medium">{c.valor}</span>{c.es_principal && " (principal)"}</li>
                  ))}
                  {canales.datos?.results?.length === 0 && <li className="text-slate-400">Sin canales registrados.</li>}
                </ul>
              </Tarjeta>
              <Tarjeta>
                <h3 className="mb-2 font-semibold text-slate-800">Recorridos que lidera</h3>
                <ul className="space-y-1 text-sm">
                  {(recorridos.datos?.results || []).map((r) => (
                    <li key={r.id} className="flex items-center justify-between gap-2">
                      <Link to={`/panel/turismo/recorridos/${r.id}`} className="font-medium text-teal-700 hover:underline">{r.nombre_comercial}</Link>
                      <Insignia valor={r.estado_codigo} />
                    </li>
                  ))}
                  {recorridos.datos?.results?.length === 0 && <li className="text-slate-400">Aún no lidera recorridos.</li>}
                </ul>
              </Tarjeta>
            </div>

            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
              {RELACIONES_PRESTADOR.map((r) => <EditorRelacion key={r.ruta} base={base} relacion={r} />)}
            </div>
          </>
        )}
      </EstadoCarga>
    </div>
  );
}
