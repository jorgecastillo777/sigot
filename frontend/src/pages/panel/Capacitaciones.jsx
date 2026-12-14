import { CalendarDays, Clock, MapPin, MonitorPlay, Settings, Users } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";

import api, { mensajeError } from "../../api/cliente";
import { Alerta, Boton, EstadoCarga, Insignia, Tarjeta, Titulo, Vacio } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useApi } from "../../hooks/useApi";
import { fecha, hora } from "../../utils/formato";

export default function Capacitaciones() {
  const { tienePermiso } = useAuth();
  const [pestana, setPestana] = useState("proximas");
  const [aviso, setAviso] = useState(null);
  const [procesando, setProcesando] = useState(null);
  const proximas = useApi("/capacitaciones/", { estado: "PROGRAMADA", ordering: "fecha", page_size: 50 });
  const mias = useApi("/capacitaciones/mis-capacitaciones/");
  const puedeInscribirse = tienePermiso("capacitaciones.inscribirse");

  const accion = async (capacitacion, ruta, texto) => {
    setProcesando(capacitacion.id);
    setAviso(null);
    try {
      await api.post(`/capacitaciones/${capacitacion.id}/${ruta}/`);
      setAviso({ tipo: "exito", texto });
      proximas.recargar();
      mias.recargar();
    } catch (e) {
      setAviso({ tipo: "error", texto: mensajeError(e) });
    } finally {
      setProcesando(null);
    }
  };

  return (
    <div>
      <Titulo titulo="Capacitaciones" subtitulo="Formación para operadores turísticos y viajeros">
        {tienePermiso("capacitaciones.gestionar") && (
          <Link to="/panel/gestion/capacitaciones" className="inline-flex items-center gap-2 rounded-lg bg-teal-700 px-4 py-2 font-medium text-white hover:bg-teal-800"><Settings className="size-4" /> Gestionar</Link>
        )}
      </Titulo>
      <div className="mb-5 flex gap-2" role="tablist">
        {[["proximas", "Próximas"], ["historial", "Mi historial"]].map(([clave, texto]) => (
          <button key={clave} role="tab" aria-selected={pestana === clave} onClick={() => setPestana(clave)} className={`rounded-full px-4 py-2 text-sm font-medium ${pestana === clave ? "bg-teal-700 text-white" : "bg-white text-slate-600 ring-1 ring-slate-300"}`}>{texto}</button>
        ))}
      </div>
      {aviso && <Alerta tipo={aviso.tipo} className="mb-4">{aviso.texto}</Alerta>}

      {pestana === "proximas" ? (
        <EstadoCarga cargando={proximas.cargando && !proximas.datos} error={proximas.error} recargar={proximas.recargar}>
          {proximas.datos?.results?.length === 0 ? (
            <Vacio titulo="No hay capacitaciones programadas" texto="Te avisaremos cuando abramos nuevas sesiones." />
          ) : (
            <div className="grid gap-4 md:grid-cols-2">
              {proximas.datos?.results?.map((c) => (
                <Tarjeta key={c.id} className="flex flex-col gap-3">
                  <div className="flex items-start justify-between gap-2">
                    <h2 className="text-lg font-bold text-slate-800">{c.titulo}</h2>
                    <Insignia valor={c.modalidad === "VIRTUAL" ? "PROGRAMADA" : "VIGENTE"} texto={c.modalidad_display} />
                  </div>
                  <p className="text-sm text-slate-600">{c.descripcion}</p>
                  <ul className="space-y-1 text-sm text-slate-600">
                    <li className="flex items-center gap-2"><CalendarDays className="size-4 text-teal-700" /> {fecha(c.fecha)}</li>
                    <li className="flex items-center gap-2"><Clock className="size-4 text-teal-700" /> {hora(c.hora_inicio)} – {hora(c.hora_fin)} · {c.instructor}</li>
                    <li className="flex items-center gap-2">{c.modalidad === "VIRTUAL" ? <MonitorPlay className="size-4 text-teal-700" /> : <MapPin className="size-4 text-teal-700" />} {c.modalidad === "VIRTUAL" ? (c.inscrito && c.enlace ? <a href={c.enlace} target="_blank" rel="noreferrer" className="text-teal-700 underline">Enlace de la sesión</a> : "En línea (el enlace se muestra al inscribirte)") : c.lugar}</li>
                    <li className="flex items-center gap-2"><Users className="size-4 text-teal-700" /> {c.cupos_disponibles} cupos disponibles · {c.dirigida_a_display}</li>
                  </ul>
                  {puedeInscribirse && (
                    <div className="mt-auto pt-2">
                      {c.inscrito ? (
                        <Boton variante="secundario" cargando={procesando === c.id} onClick={() => accion(c, "cancelar-inscripcion", "Inscripción cancelada.")}>Cancelar inscripción</Boton>
                      ) : (
                        <Boton disabled={c.cupos_disponibles <= 0} cargando={procesando === c.id} onClick={() => accion(c, "inscribirse", "¡Inscripción confirmada!")}>{c.cupos_disponibles > 0 ? "Inscribirme" : "Sin cupos"}</Boton>
                      )}
                    </div>
                  )}
                </Tarjeta>
              ))}
            </div>
          )}
        </EstadoCarga>
      ) : (
        <EstadoCarga cargando={mias.cargando} error={mias.error} recargar={mias.recargar}>
          {mias.datos?.length === 0 ? (
            <Vacio titulo="Aún no te has inscrito en capacitaciones" />
          ) : (
            <div className="overflow-x-auto rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
                  <tr><th className="px-4 py-3">Capacitación</th><th className="px-4 py-3">Fecha</th><th className="px-4 py-3">Estado</th><th className="px-4 py-3">Asistencia</th></tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {mias.datos?.map((p) => (
                    <tr key={p.id}>
                      <td className="px-4 py-3 font-medium">{p.capacitacion.titulo}</td>
                      <td className="px-4 py-3">{fecha(p.capacitacion.fecha)}</td>
                      <td className="px-4 py-3"><Insignia valor={p.capacitacion.estado} texto={p.capacitacion.estado_display} /></td>
                      <td className="px-4 py-3">{p.asistio === null ? "Sin registrar" : p.asistio ? <Insignia valor="APROBADO" texto="Asistió" /> : <Insignia valor="CANCELADA" texto="No asistió" />}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </EstadoCarga>
      )}
    </div>
  );
}
