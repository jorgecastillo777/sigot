import { Plus, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";

import api, { erroresDeCampos, mensajeError } from "../../api/cliente";
import { Alerta, Boton, Campo, EstadoCarga, Tarjeta, Titulo } from "../../components/ui";
import { useApi } from "../../hooks/useApi";

const itemVacio = () => ({ hora_inicio: "08:00", duracion_minutos: 60, titulo: "", descripcion: "", actividad: "", destino: "", lugar: "" });
const minutos = (horaTexto) => {
  const [h, m] = horaTexto.split(":").map(Number);
  return h * 60 + m;
};

function validarDias(dias) {
  const errores = {};
  dias.forEach((dia, d) => {
    if (!dia.titulo.trim()) errores[`dias.${d}.titulo`] = "Escriba un título para el día.";
    const ordenados = [];
    dia.items.forEach((item, i) => {
      const base = `dias.${d}.items.${i}`;
      if (!item.titulo.trim()) errores[`${base}.titulo`] = "Obligatorio.";
      if (!item.hora_inicio) errores[`${base}.hora_inicio`] = "Obligatorio.";
      if (!(Number(item.duracion_minutos) >= 5)) errores[`${base}.duracion_minutos`] = "Mínimo 5 min.";
      else if (item.hora_inicio && minutos(item.hora_inicio) + Number(item.duracion_minutos) > 24 * 60) errores[`${base}.duracion_minutos`] = "Termina después de medianoche.";
      if (item.hora_inicio) ordenados.push([minutos(item.hora_inicio), minutos(item.hora_inicio) + Number(item.duracion_minutos), i]);
    });
    ordenados.sort((a, b) => a[0] - b[0]);
    for (let k = 1; k < ordenados.length; k++) {
      if (ordenados[k][0] < ordenados[k - 1][1]) errores[`dias.${d}.items.${ordenados[k][2]}.hora_inicio`] = "Se cruza con la actividad anterior.";
    }
  });
  return errores;
}

export default function EditorItinerario() {
  const { id } = useParams();
  const paquete = useApi(`/paquetes/${id}/`);
  const itinerario = useApi(`/paquetes/${id}/itinerario/`);
  const [descripcion, setDescripcion] = useState("");
  const [dias, setDias] = useState([]);
  const [errores, setErrores] = useState({});
  const [estado, setEstado] = useState({ guardando: false, mensaje: null });
  const p = paquete.datos;

  useEffect(() => {
    if (!p || !itinerario.datos) return;
    const existentes = Object.fromEntries(itinerario.datos.dias.map((d) => [d.numero_dia, d]));
    setDescripcion(itinerario.datos.descripcion_general || "");
    setDias(
      Array.from({ length: p.duracion_dias }, (_, i) => {
        const d = existentes[i + 1];
        return {
          numero_dia: i + 1,
          titulo: d?.titulo || "",
          descripcion: d?.descripcion || "",
          hotel: d?.hotel ?? "",
          items: (d?.items || []).map((it) => ({ ...it, hora_inicio: it.hora_inicio.slice(0, 5), actividad: it.actividad ?? "", destino: it.destino ?? "", lugar: it.lugar || "", descripcion: it.descripcion || "" })),
        };
      }),
    );
  }, [p, itinerario.datos]);

  const cambiarDia = (d, cambios) => setDias(dias.map((dia, i) => (i === d ? { ...dia, ...cambios } : dia)));
  const cambiarItem = (d, k, cambios) => cambiarDia(d, { items: dias[d].items.map((it, j) => (j === k ? { ...it, ...cambios } : it)) });

  const guardar = async () => {
    const encontrados = validarDias(dias);
    setErrores(encontrados);
    if (Object.keys(encontrados).length) return setEstado({ guardando: false, mensaje: { tipo: "error", texto: "Revise los campos marcados." } });
    setEstado({ guardando: true, mensaje: null });
    const nulo = (v) => (v === "" || v === null ? null : Number(v));
    try {
      await api.put(`/paquetes/${id}/itinerario/`, {
        descripcion_general: descripcion,
        dias: dias.map((dia) => ({ ...dia, hotel: nulo(dia.hotel), items: dia.items.map((it) => ({ ...it, duracion_minutos: Number(it.duracion_minutos), actividad: nulo(it.actividad), destino: nulo(it.destino) })) })),
      });
      setEstado({ guardando: false, mensaje: { tipo: "exito", texto: "Itinerario guardado." } });
    } catch (e) {
      setErrores(erroresDeCampos(e));
      setEstado({ guardando: false, mensaje: { tipo: "error", texto: mensajeError(e) } });
    }
  };

  return (
    <EstadoCarga cargando={paquete.cargando || itinerario.cargando} error={paquete.error || itinerario.error}>
      {p && (
        <div className="space-y-4">
          <Link to="/panel/gestion/paquetes" className="text-sm text-teal-700 hover:underline">← Paquetes</Link>
          <Titulo titulo={`Itinerario: ${p.nombre}`} subtitulo={`${p.duracion_dias} días / ${p.noches} noches`}>
            <Boton cargando={estado.guardando} onClick={guardar}>Guardar itinerario</Boton>
          </Titulo>
          {estado.mensaje && <Alerta tipo={estado.mensaje.tipo}>{estado.mensaje.texto}</Alerta>}
          <Campo como="textarea" name="descripcion_general" etiqueta="Descripción general" value={descripcion} onChange={(e) => setDescripcion(e.target.value)} />
          {dias.map((dia, d) => (
            <Tarjeta key={dia.numero_dia} className="space-y-3">
              <div className="grid gap-3 sm:grid-cols-[4rem_1fr_16rem] sm:items-start">
                <span className="flex size-12 items-center justify-center rounded-full bg-teal-700 text-lg font-bold text-white">{dia.numero_dia}</span>
                <Campo name={`titulo-${d}`} etiqueta="Título del día" required value={dia.titulo} onChange={(e) => cambiarDia(d, { titulo: e.target.value })} error={errores[`dias.${d}.titulo`]} />
                <Campo como="select" name={`hotel-${d}`} etiqueta="Hotel de la noche" value={dia.hotel} onChange={(e) => cambiarDia(d, { hotel: e.target.value })} error={errores[`dias.${d}.hotel`]}>
                  <option value="">Sin alojamiento</option>
                  {p.hoteles.map(({ hotel }) => <option key={hotel.id} value={hotel.id}>{hotel.nombre}</option>)}
                </Campo>
              </div>
              <Campo como="textarea" rows={2} name={`descripcion-${d}`} etiqueta="Descripción del día" value={dia.descripcion} onChange={(e) => cambiarDia(d, { descripcion: e.target.value })} />
              {dia.items.map((item, k) => (
                <div key={k} className="grid gap-2 rounded-xl bg-slate-50 p-3 sm:grid-cols-6">
                  <Campo type="time" name={`hora-${d}-${k}`} etiqueta="Hora" value={item.hora_inicio} onChange={(e) => cambiarItem(d, k, { hora_inicio: e.target.value })} error={errores[`dias.${d}.items.${k}.hora_inicio`]} />
                  <Campo type="number" min={5} step={5} name={`duracion-${d}-${k}`} etiqueta="Minutos" value={item.duracion_minutos} onChange={(e) => cambiarItem(d, k, { duracion_minutos: e.target.value })} error={errores[`dias.${d}.items.${k}.duracion_minutos`]} />
                  <Campo name={`titulo-${d}-${k}`} etiqueta="Actividad / momento" className="sm:col-span-2" value={item.titulo} onChange={(e) => cambiarItem(d, k, { titulo: e.target.value })} error={errores[`dias.${d}.items.${k}.titulo`]} />
                  <Campo como="select" name={`actividad-${d}-${k}`} etiqueta="Actividad del paquete" className="sm:col-span-2" value={item.actividad} onChange={(e) => {
                    const actividad = p.actividades.find((a) => String(a.id) === e.target.value);
                    cambiarItem(d, k, { actividad: e.target.value, ...(actividad && !item.titulo ? { titulo: actividad.nombre, duracion_minutos: actividad.duracion_minutos } : {}) });
                  }} error={errores[`dias.${d}.items.${k}.actividad`]}>
                    <option value="">Ninguna</option>
                    {p.actividades.map((a) => <option key={a.id} value={a.id}>{a.nombre}</option>)}
                  </Campo>
                  <Campo como="select" name={`destino-${d}-${k}`} etiqueta="Destino" className="sm:col-span-2" value={item.destino} onChange={(e) => cambiarItem(d, k, { destino: e.target.value })} error={errores[`dias.${d}.items.${k}.destino`]}>
                    <option value="">-</option>
                    {p.destinos.map((x) => <option key={x.id} value={x.id}>{x.nombre}</option>)}
                  </Campo>
                  <Campo name={`lugar-${d}-${k}`} etiqueta="Lugar" className="sm:col-span-3" value={item.lugar} onChange={(e) => cambiarItem(d, k, { lugar: e.target.value })} />
                  <div className="flex items-end justify-end">
                    <Boton variante="fantasma" onClick={() => cambiarDia(d, { items: dia.items.filter((_, j) => j !== k) })} aria-label="Quitar actividad"><Trash2 className="size-4 text-red-600" /></Boton>
                  </div>
                </div>
              ))}
              <Boton variante="secundario" tamano="sm" onClick={() => cambiarDia(d, { items: [...dia.items, itemVacio()] })}><Plus className="size-4" /> Agregar actividad</Boton>
            </Tarjeta>
          ))}
        </div>
      )}
    </EstadoCarga>
  );
}
