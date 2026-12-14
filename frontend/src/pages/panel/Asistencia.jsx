import { Search, Trash2, UserPlus } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";

import api, { mensajeError } from "../../api/cliente";
import { Alerta, Boton, EstadoCarga, Tarjeta, Titulo, Vacio } from "../../components/ui";
import { useApi } from "../../hooks/useApi";
import { fecha, hoyISO } from "../../utils/formato";

const ROL_POR_PUBLICO = { OPERADORES: "OPERADOR", CLIENTES: "CLIENTE" };
const NOMBRE_ROL = { OPERADOR: "Operador", CLIENTE: "Cliente" };

/** Busca usuarios activos del público de la capacitación y los inscribe (solo administrador). */
function AgregarParticipante({ capacitacion, inscritos, onAgregado }) {
  const [texto, setTexto] = useState("");
  const [resultados, setResultados] = useState(null);
  const [estado, setEstado] = useState({ buscando: false, agregando: null, error: null, exito: null });
  const rol = ROL_POR_PUBLICO[capacitacion.dirigida_a];

  const buscar = async (e) => {
    e.preventDefault();
    if (texto.trim().length < 2) return setEstado({ buscando: false, agregando: null, error: "Escriba al menos 2 caracteres del nombre, correo o documento.", exito: null });
    setEstado({ buscando: true, agregando: null, error: null, exito: null });
    try {
      const { data } = await api.get("/usuarios/", { params: { search: texto.trim(), is_active: true, page_size: 8, ...(rol ? { rol } : {}) } });
      setResultados(data.results.filter((u) => u.rol !== "ADMIN"));
      setEstado({ buscando: false, agregando: null, error: null, exito: null });
    } catch (error) {
      setEstado({ buscando: false, agregando: null, error: mensajeError(error), exito: null });
    }
  };

  const agregar = async (usuario) => {
    setEstado({ buscando: false, agregando: usuario.id, error: null, exito: null });
    try {
      await api.post(`/capacitaciones/${capacitacion.id}/participantes/`, { usuario: usuario.id });
      setEstado({ buscando: false, agregando: null, error: null, exito: `Listo: ${usuario.nombre_completo} ya está en la lista de participantes.` });
      onAgregado();
    } catch (error) {
      setEstado({ buscando: false, agregando: null, error: mensajeError(error), exito: null });
    }
  };

  return (
    <Tarjeta className="mb-5 space-y-3">
      <h2 className="flex items-center gap-2 font-semibold text-slate-800"><UserPlus className="size-5 text-teal-700" /> Agregar participante</h2>
      {capacitacion.cupos_disponibles <= 0 ? (
        <Alerta tipo="aviso">No quedan cupos. Aumente el cupo de la capacitación para inscribir a más personas.</Alerta>
      ) : (
        <>
          <p className="text-sm text-slate-500">
            Dirigida a: {capacitacion.dirigida_a_display.toLowerCase()} · {capacitacion.cupos_disponibles} cupos disponibles.
          </p>
          <form noValidate onSubmit={buscar} className="flex gap-2">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-3 size-4 text-slate-400" />
              <input value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Nombre, correo o documento" aria-label="Buscar usuario" className="w-full rounded-lg border border-slate-300 bg-white py-2.5 pl-9 pr-3 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
            </div>
            <Boton type="submit" variante="secundario" cargando={estado.buscando}>Buscar</Boton>
          </form>
          {estado.error && <Alerta tipo="error">{estado.error}</Alerta>}
          {estado.exito && <Alerta tipo="exito">{estado.exito}</Alerta>}
          {resultados?.length === 0 && <p className="text-sm text-slate-500">No se encontraron usuarios activos con ese dato{rol ? ` entre los ${capacitacion.dirigida_a_display.toLowerCase()}` : ""}.</p>}
          {resultados?.length > 0 && (
            <ul className="divide-y divide-slate-100 rounded-lg ring-1 ring-slate-200">
              {resultados.map((u) => (
                <li key={u.id} className="flex items-center justify-between gap-3 px-3 py-2">
                  <div>
                    <p className="font-medium text-slate-800">{u.nombre_completo}</p>
                    <p className="text-xs text-slate-500">{u.email} · {NOMBRE_ROL[u.rol] || u.rol}</p>
                  </div>
                  {inscritos.has(u.id) ? (
                    <span className="text-xs font-medium text-emerald-700">Inscrito</span>
                  ) : (
                    <Boton tamano="sm" cargando={estado.agregando === u.id} onClick={() => agregar(u)}>Inscribir</Boton>
                  )}
                </li>
              ))}
            </ul>
          )}
        </>
      )}
    </Tarjeta>
  );
}

export default function Asistencia() {
  const { id } = useParams();
  const capacitacion = useApi(`/capacitaciones/${id}/`);
  const participantes = useApi(`/capacitaciones/${id}/participantes/`);
  const [marcas, setMarcas] = useState({});
  const [estado, setEstado] = useState({ guardando: false, mensaje: null });

  useEffect(() => {
    // Conserva lo que ya se marcó en pantalla y agrega a los nuevos inscritos con su valor guardado.
    if (participantes.datos) setMarcas((actuales) => Object.fromEntries(participantes.datos.map((p) => [p.id, p.id in actuales ? actuales[p.id] : Boolean(p.asistio)])));
  }, [participantes.datos]);

  const c = capacitacion.datos;
  const puedeRegistrar = c && c.fecha <= hoyISO();
  const inscritos = new Set((participantes.datos || []).map((p) => p.usuario));
  const asistencia = c?.porcentaje_asistencia == null ? "asistencia sin registrar" : `${c.porcentaje_asistencia}% de asistencia`;
  const recargarTodo = () => {
    participantes.recargar();
    capacitacion.recargar();
  };

  const guardar = async () => {
    setEstado({ guardando: true, mensaje: null });
    try {
      await api.post(`/capacitaciones/${id}/asistencia/`, Object.entries(marcas).map(([participante, asistio]) => ({ participante: Number(participante), asistio })));
      setEstado({ guardando: false, mensaje: { tipo: "exito", texto: "Asistencia guardada." } });
      recargarTodo();
    } catch (e) {
      setEstado({ guardando: false, mensaje: { tipo: "error", texto: mensajeError(e) } });
    }
  };
  const quitar = async (p) => {
    if (!window.confirm(`¿Quitar a ${p.usuario_nombre} de la capacitación?`)) return;
    try {
      await api.delete(`/capacitaciones/${id}/participantes/${p.id}/`);
      recargarTodo();
    } catch (e) {
      setEstado({ guardando: false, mensaje: { tipo: "error", texto: mensajeError(e) } });
    }
  };

  return (
    <EstadoCarga cargando={!c || !participantes.datos} error={capacitacion.error || participantes.error}>
      {c && participantes.datos && (
        <div>
          <Link to="/panel/gestion/capacitaciones" className="text-sm text-teal-700 hover:underline">← Capacitaciones</Link>
          <Titulo titulo={c.titulo} subtitulo={`${fecha(c.fecha)} · ${c.modalidad_display} · ${c.inscritos} inscritos · ${asistencia}`} />
          {c.estado === "PROGRAMADA" && <AgregarParticipante capacitacion={c} inscritos={inscritos} onAgregado={recargarTodo} />}
          {!puedeRegistrar && <Alerta tipo="info" className="mb-4">La asistencia se podrá registrar desde el día de la capacitación.</Alerta>}
          {estado.mensaje && <Alerta tipo={estado.mensaje.tipo} className="mb-4">{estado.mensaje.texto}</Alerta>}
          {participantes.datos.length === 0 ? (
            <Vacio titulo="Aún no hay inscritos" />
          ) : (
            <Tarjeta className="p-0">
              <ul className="divide-y divide-slate-100">
                {participantes.datos.map((p) => (
                  <li key={p.id} className="flex items-center justify-between gap-3 px-5 py-3">
                    <div>
                      <p className="font-medium">{p.usuario_nombre}</p>
                      <p className="text-xs text-slate-500">{p.usuario_email} · {NOMBRE_ROL[p.usuario_rol] || p.usuario_rol}</p>
                    </div>
                    <div className="flex items-center gap-3">
                      <label className="flex items-center gap-2 text-sm">
                        <input type="checkbox" className="size-4 accent-teal-700" disabled={!puedeRegistrar} checked={Boolean(marcas[p.id])} onChange={(e) => setMarcas({ ...marcas, [p.id]: e.target.checked })} /> Asistió
                      </label>
                      <button onClick={() => quitar(p)} className="rounded-lg p-1.5 text-red-500 hover:bg-red-50" aria-label={`Quitar a ${p.usuario_nombre}`}><Trash2 className="size-4" /></button>
                    </div>
                  </li>
                ))}
              </ul>
              {puedeRegistrar && (
                <div className="border-t border-slate-200 p-4 text-right">
                  <Boton cargando={estado.guardando} onClick={guardar}>Guardar asistencia</Boton>
                </div>
              )}
            </Tarjeta>
          )}
        </div>
      )}
    </EstadoCarga>
  );
}
