import { Minus, Plus, Users } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import api, { erroresDeCampos, mensajeError } from "../api/cliente";
import { Alerta, Boton, Campo, EstadoCarga, Tarjeta } from "../components/ui";
import { FichaViajero, MIN_GRUPO, ResumenPrecio, useCalculo, useViajeros, validarViajeros, viajeroDesdeUsuario, viajeroVacio } from "../components/Viajeros";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { fecha } from "../utils/formato";

export default function Reservar() {
  const { salidaId } = useParams();
  const { usuario, esCliente, tienePermiso } = useAuth();
  const navegar = useNavigate();
  const salida = useApi(`/salidas/${salidaId}/`);
  const paquete = useApi(salida.datos ? `/paquetes/${salida.datos.paquete}/` : null);
  const { viajeros, setViajeros, errores, setErrores, actualizar, alternarSeguro, quitarErrores } = useViajeros([viajeroDesdeUsuario(usuario)]);
  const [nombreGrupo, setNombreGrupo] = useState("");
  const [observaciones, setObservaciones] = useState("");
  const [mensaje, setMensaje] = useState(null);
  const [enviando, setEnviando] = useState(false);

  const personas = viajeros.length;
  const tipo = personas >= MIN_GRUPO ? "GRUPAL" : "INDIVIDUAL";
  const p = paquete.datos;
  const cuposDisponibles = salida.datos?.cupos_disponibles ?? 0;
  const calculo = useCalculo(p?.id, viajeros);

  if (!esCliente || !tienePermiso("reservas.crear")) {
    return (
      <div className="mx-auto max-w-xl p-8">
        <Alerta tipo="aviso">
          Solo los clientes reservan desde aquí.{" "}
          {tienePermiso("reservas.gestionar") ? (
            <>Para registrar la reserva de un cliente use <Link to="/panel/reservas/nueva" className="font-semibold underline">Nueva reserva</Link> en su panel.</>
          ) : (
            "Su rol no puede realizar reservas."
          )}
        </Alerta>
      </div>
    );
  }

  const confirmar = async (e) => {
    e.preventDefault();
    setMensaje(null);
    const encontrados = validarViajeros(viajeros, tipo, nombreGrupo);
    if (personas < (p.personas_minimas || 1)) encontrados.num_personas = `Este paquete requiere mínimo ${p.personas_minimas} personas.`;
    if (personas > cuposDisponibles) encontrados.num_personas = `Solo quedan ${cuposDisponibles} cupos en esta salida.`;
    setErrores(encontrados);
    if (Object.keys(encontrados).length) return setMensaje(encontrados.num_personas || "Revise los datos de los viajeros marcados en rojo.");
    setEnviando(true);
    try {
      const { data } = await api.post("/reservas/", {
        salida: Number(salidaId), tipo, num_personas: personas, nombre_grupo: tipo === "GRUPAL" ? nombreGrupo : "", observaciones, viajeros,
      });
      navegar(`/panel/reservas/${data.id}`, { state: { creada: true } });
    } catch (error) {
      setErrores(erroresDeCampos(error));
      setMensaje(mensajeError(error));
    } finally {
      setEnviando(false);
    }
  };

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <EstadoCarga cargando={salida.cargando || paquete.cargando} error={salida.error || paquete.error}>
        {p && salida.datos && (
          <form noValidate onSubmit={confirmar} className="grid gap-6 lg:grid-cols-[1fr_22rem]">
            <div className="space-y-5">
              <div>
                <Link to={`/paquetes/${p.id}`} className="text-sm text-teal-700 hover:underline">← Volver al paquete</Link>
                <h1 className="mt-1 text-2xl font-bold text-slate-800">Reservar: {p.nombre}</h1>
                <p className="text-slate-500">Salida {fecha(salida.datos.fecha_salida)} · regreso {fecha(salida.datos.fecha_regreso)} · {cuposDisponibles} cupos disponibles</p>
              </div>
              {mensaje && <Alerta tipo="error">{mensaje}</Alerta>}
              <Tarjeta className="flex flex-wrap items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  <Users className="size-6 text-teal-700" />
                  <div>
                    <p className="font-semibold text-slate-800">{personas} viajero(s) · Reserva {tipo === "GRUPAL" ? "grupal" : "individual"}</p>
                    <p className="text-xs text-slate-500">Desde {MIN_GRUPO} personas la reserva es grupal.</p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Boton variante="secundario" tamano="sm" disabled={personas <= 1} onClick={() => setViajeros(viajeros.slice(0, -1))} aria-label="Quitar viajero"><Minus className="size-4" /></Boton>
                  <span className="w-8 text-center text-lg font-bold">{personas}</span>
                  <Boton variante="secundario" tamano="sm" disabled={personas >= cuposDisponibles} onClick={() => setViajeros([...viajeros, viajeroVacio()])} aria-label="Agregar viajero"><Plus className="size-4" /></Boton>
                </div>
                {tipo === "GRUPAL" && (
                  <Campo
                    name="nombre_grupo" etiqueta="Nombre del grupo" required value={nombreGrupo} error={errores.nombre_grupo} className="w-full"
                    onChange={(e) => {
                      setNombreGrupo(e.target.value);
                      quitarErrores(["nombre_grupo"]);
                    }}
                  />
                )}
              </Tarjeta>

              {viajeros.map((v, i) => (
                <FichaViajero key={i} indice={i} viajero={v} errores={errores} seguros={p.seguros} onCambiar={(cambios) => actualizar(i, cambios)} onSeguro={(id) => alternarSeguro(i, id)} />
              ))}
              <Campo como="textarea" name="observaciones" etiqueta="Observaciones (opcional)" placeholder="Alergias, necesidades especiales, solicitudes..." value={observaciones} onChange={(e) => setObservaciones(e.target.value)} />
            </div>

            <aside className="lg:sticky lg:top-20 lg:h-fit">
              <Tarjeta className="space-y-3">
                <h2 className="text-lg font-bold text-slate-800">Resumen</h2>
                <ResumenPrecio calculo={calculo} personas={personas} />
                <Boton type="submit" variante="acento" tamano="lg" className="w-full" cargando={enviando}>Confirmar reserva</Boton>
                <p className="text-xs text-slate-500">Los cupos quedan apartados al confirmar. Podrás pagar en línea desde el detalle de la reserva.</p>
              </Tarjeta>
            </aside>
          </form>
        )}
      </EstadoCarga>
    </div>
  );
}
