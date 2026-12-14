import { Minus, Plus, Search, UserRound, Users } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router";

import api, { erroresDeCampos, mensajeError } from "../../api/cliente";
import { Alerta, Boton, Campo, Tarjeta, Titulo } from "../../components/ui";
import { FichaViajero, MIN_GRUPO, ResumenPrecio, useCalculo, useViajeros, validarViajeros, viajeroDesdeUsuario, viajeroVacio } from "../../components/Viajeros";
import { useAuth } from "../../context/AuthContext";
import { useApi } from "../../hooks/useApi";
import { fecha } from "../../utils/formato";

/** Busca clientes registrados por nombre, correo o documento (GET /clientes/). */
function BuscadorCliente({ cliente, onSeleccionar, error }) {
  const [texto, setTexto] = useState("");
  const [resultados, setResultados] = useState(null);
  const [estado, setEstado] = useState({ buscando: false, error: null });

  const buscar = async () => {
    if (texto.trim().length < 2) return setEstado({ buscando: false, error: "Escriba al menos 2 caracteres del nombre, correo o documento." });
    setEstado({ buscando: true, error: null });
    try {
      const { data } = await api.get("/clientes/", { params: { search: texto.trim(), page_size: 8 } });
      setResultados(data.results);
      setEstado({ buscando: false, error: null });
    } catch (e) {
      setEstado({ buscando: false, error: mensajeError(e) });
    }
  };

  if (cliente) {
    return (
      <Tarjeta className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <UserRound className="size-8 rounded-full bg-teal-50 p-1.5 text-teal-700" />
          <div>
            <p className="text-xs uppercase text-slate-500">Cliente</p>
            <p className="font-semibold text-slate-800">{cliente.nombre_completo}</p>
            <p className="text-sm text-slate-500">{cliente.email}{cliente.telefono ? ` · ${cliente.telefono}` : ""}</p>
          </div>
        </div>
        <Boton variante="secundario" tamano="sm" onClick={() => onSeleccionar(null)}>Cambiar cliente</Boton>
      </Tarjeta>
    );
  }

  return (
    <Tarjeta className="space-y-3">
      <h2 className="font-semibold text-slate-800">1. Cliente</h2>
      <p className="text-sm text-slate-500">La reserva queda a nombre de un cliente registrado en SIGOT. Él la verá en "Mis reservas" y recibirá la confirmación por correo.</p>
      <div className="flex gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-3 size-4 text-slate-400" />
          <input
            value={texto}
            onChange={(e) => setTexto(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                e.preventDefault(); // no enviar el formulario de la reserva
                buscar();
              }
            }}
            placeholder="Nombre, correo o documento del cliente"
            aria-label="Buscar cliente"
            aria-invalid={Boolean(error)}
            className={`w-full rounded-lg border bg-white py-2.5 pl-9 pr-3 outline-none focus:ring-2 ${error ? "border-red-400 focus:ring-red-100" : "border-slate-300 focus:border-teal-600 focus:ring-teal-100"}`}
          />
        </div>
        <Boton variante="secundario" cargando={estado.buscando} onClick={buscar}>Buscar</Boton>
      </div>
      {(estado.error || error) && <p className="text-sm text-red-600">{estado.error || error}</p>}
      {resultados?.length === 0 && (
        <Alerta tipo="info">No hay clientes con ese dato. El cliente debe <strong>crear su cuenta</strong> en SIGOT (opción "Regístrate") y luego podrá registrar su reserva.</Alerta>
      )}
      {resultados?.length > 0 && (
        <ul className="divide-y divide-slate-100 rounded-lg ring-1 ring-slate-200">
          {resultados.map((c) => (
            <li key={c.id} className="flex items-center justify-between gap-3 px-3 py-2">
              <div>
                <p className="font-medium text-slate-800">{c.nombre_completo}</p>
                <p className="text-xs text-slate-500">{c.email}{c.numero_documento ? ` · ${c.tipo_documento} ${c.numero_documento}` : ""}</p>
              </div>
              <Boton tamano="sm" onClick={() => onSeleccionar(c)}>Seleccionar</Boton>
            </li>
          ))}
        </ul>
      )}
    </Tarjeta>
  );
}

export default function NuevaReserva() {
  const { esAdmin } = useAuth();
  const navegar = useNavigate();
  const [cliente, setCliente] = useState(null);
  const [paqueteId, setPaqueteId] = useState("");
  const [salidaId, setSalidaId] = useState("");
  const [nombreGrupo, setNombreGrupo] = useState("");
  const [observaciones, setObservaciones] = useState("");
  const [mensaje, setMensaje] = useState(null);
  const [enviando, setEnviando] = useState(false);
  const { viajeros, setViajeros, errores, setErrores, actualizar, alternarSeguro, quitarErrores } = useViajeros([viajeroVacio(true)]);

  const paquetes = useApi("/paquetes/", esAdmin ? { page_size: 200 } : { mios: true, page_size: 200 });
  const paquete = useApi(paqueteId ? `/paquetes/${paqueteId}/` : null);
  const p = paquete.datos && String(paquete.datos.id) === paqueteId ? paquete.datos : null;
  const publicados = (paquetes.datos?.results || []).filter((x) => x.estado === "PUBLICADO");
  const salidas = (p?.salidas || []).filter((s) => s.reservable);
  const salida = salidas.find((s) => String(s.id) === salidaId);
  const personas = viajeros.length;
  const tipo = personas >= MIN_GRUPO ? "GRUPAL" : "INDIVIDUAL";
  const calculo = useCalculo(p?.id, viajeros);

  const elegirCliente = (c) => {
    setCliente(c);
    quitarErrores(["cliente"]);
    // El primer viajero se completa con los datos del cliente (y se limpian sus errores); el operador puede cambiarlos.
    if (c) actualizar(0, viajeroDesdeUsuario(c, viajeros[0]?.seguros || []));
  };
  const elegirPaquete = (id) => {
    setPaqueteId(id);
    setSalidaId("");
    setViajeros((actuales) => actuales.map((v) => ({ ...v, seguros: [] }))); // los seguros dependen del paquete
    quitarErrores(["paquete", "salida"]);
  };

  const confirmar = async (e) => {
    e.preventDefault();
    setMensaje(null);
    const encontrados = validarViajeros(viajeros, tipo, nombreGrupo);
    if (!cliente) encontrados.cliente = "Seleccione el cliente al que pertenece la reserva.";
    if (!paqueteId) encontrados.paquete = "Seleccione un paquete.";
    if (!salida) encontrados.salida = "Seleccione la fecha de salida.";
    else if (personas > salida.cupos_disponibles) encontrados.num_personas = `Solo quedan ${salida.cupos_disponibles} cupos en esta salida.`;
    if (p && personas < (p.personas_minimas || 1)) encontrados.num_personas = `Este paquete requiere mínimo ${p.personas_minimas} personas.`;
    setErrores(encontrados);
    if (Object.keys(encontrados).length) return setMensaje(encontrados.num_personas || "Revise los campos marcados en rojo.");
    setEnviando(true);
    try {
      const { data } = await api.post("/reservas/", {
        cliente: cliente.id, salida: salida.id, tipo, num_personas: personas, nombre_grupo: tipo === "GRUPAL" ? nombreGrupo : "", observaciones, viajeros,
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
    <div>
      <Link to="/panel/reservas" className="text-sm text-teal-700 hover:underline">← Reservas</Link>
      <Titulo titulo="Nueva reserva" subtitulo="Registre la reserva de un cliente que le compró por teléfono, WhatsApp o en su oficina" />
      <form noValidate onSubmit={confirmar} className="grid gap-6 lg:grid-cols-[1fr_22rem]">
        <div className="space-y-5">
          {mensaje && <Alerta tipo="error">{mensaje}</Alerta>}
          <BuscadorCliente cliente={cliente} onSeleccionar={elegirCliente} error={errores.cliente} />

          <Tarjeta className="space-y-3">
            <h2 className="font-semibold text-slate-800">2. Paquete y fecha</h2>
            <div className="grid gap-3 sm:grid-cols-2">
              <Campo como="select" name="paquete" etiqueta="Paquete" required value={paqueteId} onChange={(e) => elegirPaquete(e.target.value)} error={errores.paquete}>
                <option value="">{paquetes.cargando ? "Cargando..." : "Seleccione..."}</option>
                {publicados.map((x) => <option key={x.id} value={x.id}>{x.nombre}</option>)}
              </Campo>
              <Campo
                como="select" name="salida" etiqueta="Fecha de salida" required value={salidaId} disabled={!p} error={errores.salida}
                onChange={(e) => {
                  setSalidaId(e.target.value);
                  quitarErrores(["salida"]);
                }}
              >
                <option value="">{paqueteId && !p ? "Cargando..." : "Seleccione..."}</option>
                {salidas.map((s) => <option key={s.id} value={s.id}>{fecha(s.fecha_salida)} · {s.cupos_disponibles} cupos</option>)}
              </Campo>
            </div>
            {!paquetes.cargando && publicados.length === 0 && <Alerta tipo="aviso">No tiene paquetes publicados. Publique un paquete para poder registrar reservas.</Alerta>}
            {p && salidas.length === 0 && <Alerta tipo="aviso">Este paquete no tiene salidas disponibles. Agregue una en "Salidas y cupos".</Alerta>}
          </Tarjeta>

          <Tarjeta className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <Users className="size-6 text-teal-700" />
              <div>
                <p className="font-semibold text-slate-800">3. {personas} viajero(s) · Reserva {tipo === "GRUPAL" ? "grupal" : "individual"}</p>
                <p className="text-xs text-slate-500">Desde {MIN_GRUPO} personas la reserva es grupal.</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Boton variante="secundario" tamano="sm" disabled={personas <= 1} onClick={() => setViajeros(viajeros.slice(0, -1))} aria-label="Quitar viajero"><Minus className="size-4" /></Boton>
              <span className="w-8 text-center text-lg font-bold">{personas}</span>
              <Boton variante="secundario" tamano="sm" disabled={Boolean(salida) && personas >= salida.cupos_disponibles} onClick={() => setViajeros([...viajeros, viajeroVacio()])} aria-label="Agregar viajero"><Plus className="size-4" /></Boton>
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
            <FichaViajero key={i} indice={i} viajero={v} errores={errores} seguros={p?.seguros} onCambiar={(cambios) => actualizar(i, cambios)} onSeguro={(id) => alternarSeguro(i, id)} />
          ))}
          <Campo como="textarea" name="observaciones" etiqueta="Observaciones (opcional)" placeholder="Forma de pago acordada, solicitudes especiales..." value={observaciones} onChange={(e) => setObservaciones(e.target.value)} />
        </div>

        <aside className="lg:sticky lg:top-20 lg:h-fit">
          <Tarjeta className="space-y-3">
            <h2 className="text-lg font-bold text-slate-800">Resumen</h2>
            {p ? <ResumenPrecio calculo={calculo} personas={personas} /> : <p className="text-sm text-slate-500">Seleccione un paquete para calcular el valor.</p>}
            <Boton type="submit" tamano="lg" className="w-full" cargando={enviando}>Registrar reserva</Boton>
            <p className="text-xs text-slate-500">La reserva queda pendiente y los cupos apartados. Puede confirmarla o marcarla como pagada desde su detalle.</p>
          </Tarjeta>
        </aside>
      </form>
    </div>
  );
}
