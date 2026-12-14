import { FileSpreadsheet, FileText } from "lucide-react";
import { useState } from "react";

import { descargarArchivo, mensajeError } from "../../api/cliente";
import { Alerta, Boton, Campo, EstadoCarga, Tarjeta, Titulo, Vacio } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useApi } from "../../hooks/useApi";
import { dinero, fecha, fechaHora, hoyISO } from "../../utils/formato";

const TIPOS = [
  ["reservas", "Reservas"],
  ["ingresos", "Ingresos"],
  ["paquetes-mas-vendidos", "Paquetes más vendidos"],
  ["clientes", "Clientes"],
  ["actividades", "Actividades"],
  ["capacitaciones", "Capacitaciones", true],
];

function valorCelda(valor, tipo) {
  if (valor === null || valor === undefined) return "-";
  if (tipo === "moneda") return dinero(valor);
  if (tipo === "fecha") return fecha(valor);
  if (tipo === "porcentaje") return `${valor}%`;
  return valor;
}

const haceUnAnio = () => {
  const d = new Date();
  d.setFullYear(d.getFullYear() - 1);
  return d.toLocaleDateString("en-CA");
};

export default function Reportes() {
  const { esAdmin } = useAuth();
  const [tipo, setTipo] = useState("reservas");
  const [filtros, setFiltros] = useState({ fecha_desde: haceUnAnio(), fecha_hasta: hoyISO(), agrupar: "mes" });
  const [aplicados, setAplicados] = useState(filtros);
  const [descarga, setDescarga] = useState({ formato: null, error: null });
  const errorFechas = filtros.fecha_desde > filtros.fecha_hasta ? "La fecha inicial no puede ser posterior a la final." : null;
  const params = { fecha_desde: aplicados.fecha_desde, fecha_hasta: aplicados.fecha_hasta, ...(tipo === "ingresos" ? { agrupar: aplicados.agrupar } : {}) };
  const { datos, cargando, error, recargar } = useApi(`/reportes/${tipo}/`, params);
  const historial = useApi("/reportes/historial/", { page_size: 5 });

  const exportar = async (formato) => {
    setDescarga({ formato, error: null });
    try {
      await descargarArchivo(`/reportes/${tipo}/`, { ...params, formato }, `sigot-${tipo}.${formato}`);
      historial.recargar();
      setDescarga({ formato: null, error: null });
    } catch (e) {
      setDescarga({ formato: null, error: mensajeError(e) });
    }
  };

  return (
    <div>
      <Titulo titulo="Reportes" subtitulo={esAdmin ? "Información de toda la plataforma" : "Información de tu empresa"}>
        <Boton variante="secundario" disabled={!datos?.filas?.length} cargando={descarga.formato === "pdf"} onClick={() => exportar("pdf")}><FileText className="size-4" /> PDF</Boton>
        <Boton variante="exito" disabled={!datos?.filas?.length} cargando={descarga.formato === "xlsx"} onClick={() => exportar("xlsx")}><FileSpreadsheet className="size-4" /> Excel</Boton>
      </Titulo>
      <div className="mb-4 flex flex-wrap gap-2" role="tablist">
        {TIPOS.filter(([, , soloAdmin]) => !soloAdmin || esAdmin).map(([clave, texto]) => (
          <button key={clave} role="tab" aria-selected={tipo === clave} onClick={() => setTipo(clave)} className={`rounded-full px-4 py-2 text-sm font-medium ${tipo === clave ? "bg-teal-700 text-white" : "bg-white text-slate-600 ring-1 ring-slate-300"}`}>{texto}</button>
        ))}
      </div>
      <form
        noValidate
        className="mb-4 flex flex-wrap items-end gap-3 rounded-2xl bg-white p-4 shadow-sm ring-1 ring-slate-200"
        onSubmit={(e) => {
          e.preventDefault();
          if (!errorFechas) setAplicados(filtros);
        }}
      >
        <Campo type="date" name="fecha_desde" etiqueta="Desde" value={filtros.fecha_desde} max={hoyISO()} onChange={(e) => setFiltros({ ...filtros, fecha_desde: e.target.value })} error={errorFechas} />
        <Campo type="date" name="fecha_hasta" etiqueta="Hasta" value={filtros.fecha_hasta} onChange={(e) => setFiltros({ ...filtros, fecha_hasta: e.target.value })} />
        {tipo === "ingresos" && (
          <Campo como="select" name="agrupar" etiqueta="Agrupar por" value={filtros.agrupar} onChange={(e) => setFiltros({ ...filtros, agrupar: e.target.value })}>
            <option value="mes">Mes</option>
            <option value="paquete">Paquete</option>
            {esAdmin && <option value="operador">Operador</option>}
          </Campo>
        )}
        <Boton type="submit">Consultar</Boton>
      </form>
      {descarga.error && <Alerta tipo="error" className="mb-4">{descarga.error}</Alerta>}
      <EstadoCarga cargando={cargando && !datos} error={error} recargar={recargar}>
        {datos && (
          <>
            {datos.resumen && (
              <div className="mb-4 flex flex-wrap gap-3">
                {Object.entries(datos.resumen).filter(([, v]) => v !== null && typeof v !== "object").map(([clave, valor]) => (
                  <Tarjeta key={clave} className="px-4 py-3">
                    <p className="text-xs uppercase text-slate-500">{clave.replaceAll("_", " ")}</p>
                    <p className="text-lg font-bold text-slate-800">{/ingresos|valor/.test(clave) ? dinero(valor) : valor}</p>
                  </Tarjeta>
                ))}
              </div>
            )}
            {datos.filas.length === 0 ? (
              <Vacio titulo="Sin datos en este periodo" texto="Amplíe el rango de fechas." />
            ) : (
              <div className={`overflow-x-auto rounded-2xl bg-white shadow-sm ring-1 ring-slate-200 ${cargando ? "opacity-60" : ""}`}>
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
                    <tr>{datos.columnas.map((c) => <th key={c.clave} className="whitespace-nowrap px-4 py-3">{c.titulo}</th>)}</tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {datos.filas.map((fila, i) => (
                      <tr key={i} className="hover:bg-slate-50">
                        {datos.columnas.map((c) => <td key={c.clave} className="whitespace-nowrap px-4 py-2.5">{valorCelda(fila[c.clave], c.tipo)}</td>)}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}
      </EstadoCarga>
      {historial.datos?.results?.length > 0 && (
        <Tarjeta className="mt-6">
          <h2 className="mb-2 font-semibold text-slate-800">Últimas exportaciones</h2>
          <ul className="divide-y divide-slate-100 text-sm">
            {historial.datos.results.map((h) => (
              <li key={h.id} className="flex justify-between py-2"><span>{h.tipo} ({h.formato}) · {h.generado_por}</span><span className="text-slate-500">{fechaHora(h.fecha)}</span></li>
            ))}
          </ul>
        </Tarjeta>
      )}
    </div>
  );
}
