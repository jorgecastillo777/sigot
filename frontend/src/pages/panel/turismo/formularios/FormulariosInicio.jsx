import { ClipboardList, FileText, Printer } from "lucide-react";
import { Link } from "react-router";

import { EstadoCarga, Insignia, Tarjeta, Titulo, Vacio } from "../../../../components/ui";
import { useApi } from "../../../../hooks/useApi";
import { fecha } from "../../../../utils/formato";

const FORMATOS = [
  {
    codigo: "FRM-POR-MV-02", icono: ClipboardList, ruta: "/panel/turismo/formularios/portafolio",
    titulo: "Portafolio de experiencias y servicios PST",
    texto: "Formulario de recolección de información para el diseño del portafolio: identidad del PST, información comercial del recorrido, servicios complementarios e insumos visuales (bloques A a D, 20 preguntas).",
  },
  {
    codigo: "FT-TN-MV-01", icono: FileText, ruta: "/panel/turismo/formularios/ficha-tecnica",
    titulo: "Ficha técnica de diseño y estandarización de recorridos",
    texto: "Identificación y articulación, caracterización técnica y capacidad de carga, guion interpretativo por estaciones, logística, gestión del riesgo, sostenibilidad, tarifas y alistamiento (secciones 1 a 6).",
  },
];

/** Apartado de los formatos oficiales del proyecto (los mismos de Word, diligenciables en la web). */
export default function FormulariosInicio() {
  const { datos, cargando, error, recargar } = useApi("/turismo/diligenciamientos/", { page_size: 10 });

  return (
    <div>
      <Titulo titulo="Formularios oficiales" subtitulo="Madrevieja Videles · Valle del Cauca — los formatos del proyecto, diligenciables e imprimibles">
        <Link to="/panel/turismo" className="text-sm font-medium text-teal-700 hover:underline">← Turismo de naturaleza</Link>
      </Titulo>

      <div className="grid gap-6 lg:grid-cols-2">
        {FORMATOS.map(({ codigo, icono: Icono, ruta, titulo, texto }) => (
          <Tarjeta key={codigo} className="flex flex-col">
            <div className="mb-3 flex items-start gap-3">
              <span className="rounded-xl bg-teal-50 p-3 text-teal-700"><Icono className="size-6" /></span>
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Código {codigo} · Versión 1.0 - 2026</p>
                <h2 className="font-semibold text-slate-800">{titulo}</h2>
              </div>
            </div>
            <p className="mb-4 flex-1 text-sm text-slate-600">{texto}</p>
            <div className="flex flex-wrap gap-2">
              <Link to={ruta} className="rounded-lg bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800">Diligenciar nuevo</Link>
              <span className="inline-flex items-center gap-1 text-xs text-slate-500"><Printer className="size-4" /> Se puede imprimir o guardar en PDF desde el formulario.</span>
            </div>
          </Tarjeta>
        ))}
      </div>

      <Tarjeta className="mt-6">
        <h2 className="mb-3 font-semibold text-slate-800">Últimos diligenciamientos</h2>
        <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
          {datos?.results?.length ? (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="text-slate-500">
                  <tr><th className="py-2">Instrumento</th><th>Prestador</th><th>Recorrido</th><th>Fecha</th><th>Estado</th><th /></tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {datos.results.map((d) => {
                    const ruta = d.instrumento_nombre?.startsWith("FT-") ? "ficha-tecnica" : "portafolio";
                    const consulta = d.recorrido ? `?recorrido=${d.recorrido}` : `?prestador=${d.prestador}`;
                    return (
                      <tr key={d.id}>
                        <td className="py-2">{d.instrumento_nombre}</td>
                        <td>{d.prestador_nombre}</td>
                        <td>{d.recorrido_nombre || "—"}</td>
                        <td>{fecha(d.fecha_diligenciamiento)}</td>
                        <td><Insignia valor={d.estado_codigo} texto={d.estado_nombre} /></td>
                        <td className="whitespace-nowrap text-right">
                          {(ruta === "portafolio" || d.recorrido) && (
                            <Link className="font-medium text-teal-700 hover:underline" to={`/panel/turismo/formularios/${ruta}${consulta}`}>Abrir</Link>
                          )}
                          {d.estado_codigo === "DILIGENCIADO" && (
                            <Link className="ml-3 font-medium text-teal-700 hover:underline" to={`/panel/turismo/diligenciamientos/${d.id}/validar`}>Validar</Link>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          ) : <Vacio titulo="Aún no hay formularios diligenciados" texto="Empiece por el portafolio del PST y luego la ficha técnica del recorrido." />}
        </EstadoCarga>
      </Tarjeta>
    </div>
  );
}
