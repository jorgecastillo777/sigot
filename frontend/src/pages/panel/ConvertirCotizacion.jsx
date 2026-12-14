import { FileText } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import api, { erroresDeCampos, mensajeError } from "../../api/cliente";
import { Alerta, Boton, Campo, EstadoCarga, Insignia, Tarjeta, Titulo } from "../../components/ui";
import { FichaViajero, MIN_GRUPO, ResumenPrecio, useCalculo, useViajeros, validarViajeros, viajeroDesdeUsuario, viajeroVacio } from "../../components/Viajeros";
import { useApi } from "../../hooks/useApi";
import { dinero, fecha, hoyISO } from "../../utils/formato";

/** Motivo por el que la cotización no se puede convertir todavía, o null si se puede. */
function motivoBloqueo(c, cliente, clientesCargando) {
  if (c.estado === "CONVERTIDA") return "convertida";
  if (c.estado === "RECHAZADA") return "rechazada";
  if (c.vigencia_hasta < hoyISO()) return "vencida";
  if (!clientesCargando && !cliente) return "sin_cuenta";
  return null;
}

function Bloqueo({ motivo, cotizacion: c, recargarClientes, comprobando }) {
  if (motivo === "convertida") {
    return (
      <Alerta tipo="info">
        Esta cotización ya se convirtió en la reserva{" "}
        {c.reserva ? <Link to={`/panel/reservas/${c.reserva}`} className="font-semibold underline">{c.reserva_codigo}</Link> : c.reserva_codigo}.
      </Alerta>
    );
  }
  if (motivo === "rechazada") return <Alerta tipo="aviso">El cliente rechazó esta cotización. Si desea retomarla, cree una nueva cotización.</Alerta>;
  if (motivo === "vencida") {
    return (
      <Alerta tipo="aviso">
        La cotización venció el {fecha(c.vigencia_hasta)}. Edítela en <Link to="/panel/gestion/cotizaciones" className="font-semibold underline">Cotizaciones</Link> para ampliar la vigencia.
      </Alerta>
    );
  }
  return (
    <Alerta tipo="aviso">
      <p>
        {c.nombre_cliente} todavía no tiene cuenta en SIGOT con el correo <strong>{c.email_cliente}</strong>. Pídale que se registre con ese correo (opción "Regístrate") y luego compruebe de nuevo.
      </p>
      <Boton variante="secundario" tamano="sm" className="mt-2" cargando={comprobando} onClick={recargarClientes}>Comprobar de nuevo</Boton>
    </Alerta>
  );
}

export default function ConvertirCotizacion() {
  const { id } = useParams();
  const navegar = useNavigate();
  const cotizacion = useApi(`/cotizaciones/${id}/`);
  const c = cotizacion.datos;
  const paquete = useApi(c ? `/paquetes/${c.paquete}/` : null);
  const clientes = useApi(c ? "/clientes/" : null, c ? { search: c.email_cliente } : null);
  const cliente = c ? clientes.datos?.results?.find((u) => u.email.toLowerCase() === c.email_cliente.toLowerCase()) : null;
  const { viajeros, setViajeros, errores, setErrores, actualizar, alternarSeguro, quitarErrores } = useViajeros([]);
  const [salidaId, setSalidaId] = useState("");
  const [nombreGrupo, setNombreGrupo] = useState("");
  const [preparado, setPreparado] = useState(false);
  const [mensaje, setMensaje] = useState(null);
  const [enviando, setEnviando] = useState(false);
  const p = paquete.datos;
  const grupal = c ? c.num_personas >= MIN_GRUPO : false;
  const calculo = useCalculo(preparado ? p?.id : null, viajeros);

  // Prepara el formulario una sola vez: un viajero por persona cotizada, con el seguro de la cotización
  // y el titular con los datos de la cuenta del cliente.
  useEffect(() => {
    if (preparado || !c || !p || !cliente) return;
    const seguros = c.seguro ? [c.seguro] : [];
    const lista = Array.from({ length: c.num_personas }, (_, i) => viajeroVacio(i === 0, seguros));
    lista[0] = viajeroDesdeUsuario(cliente, seguros);
    setViajeros(lista);
    const cotizada = p.salidas.find((s) => s.id === c.salida && s.reservable && s.cupos_disponibles >= c.num_personas);
    setSalidaId(cotizada ? String(cotizada.id) : "");
    setNombreGrupo(`Grupo ${c.nombre_cliente}`);
    setPreparado(true);
  }, [preparado, c, p, cliente, setViajeros]);

  const confirmar = async (e) => {
    e.preventDefault();
    setMensaje(null);
    const encontrados = validarViajeros(viajeros, grupal ? "GRUPAL" : "INDIVIDUAL", nombreGrupo);
    if (!salidaId) encontrados.salida = "Seleccione la fecha de salida.";
    setErrores(encontrados);
    if (Object.keys(encontrados).length) return setMensaje("Revise los campos marcados en rojo.");
    setEnviando(true);
    try {
      const { data } = await api.post(`/cotizaciones/${id}/convertir/`, { salida: Number(salidaId), nombre_grupo: grupal ? nombreGrupo : "", viajeros });
      navegar(`/panel/reservas/${data.reserva}`, { state: { creada: true, cotizacion: data.codigo } });
    } catch (error) {
      setErrores(erroresDeCampos(error));
      setMensaje(mensajeError(error));
    } finally {
      setEnviando(false);
    }
  };

  const salidas = (p?.salidas || []).filter((s) => s.reservable);
  const motivo = c ? motivoBloqueo(c, cliente, clientes.cargando && !clientes.datos) : null;

  return (
    <EstadoCarga cargando={cotizacion.cargando || (c && paquete.cargando && !p)} error={cotizacion.error || paquete.error || clientes.error}>
      {c && (
        <div>
          <Link to="/panel/gestion/cotizaciones" className="text-sm text-teal-700 hover:underline">← Cotizaciones</Link>
          <Titulo titulo="Convertir cotización en reserva" subtitulo="Complete los datos de los viajeros y la fecha de salida; los valores se recalculan con las tarifas y ofertas vigentes" />
          <Tarjeta className="mb-5 grid gap-3 text-sm sm:grid-cols-4">
            <div className="flex items-center gap-2 sm:col-span-4">
              <FileText className="size-5 text-teal-700" />
              <span className="font-semibold text-slate-800">{c.codigo}</span>
              <Insignia valor={c.estado} texto={c.estado_display} />
            </div>
            <div><p className="text-slate-500">Cliente</p><p className="font-medium">{c.nombre_cliente}</p><p className="text-xs text-slate-500">{c.email_cliente}</p></div>
            <div><p className="text-slate-500">Paquete</p><p className="font-medium">{c.paquete_nombre}</p></div>
            <div><p className="text-slate-500">Personas</p><p className="font-medium">{c.num_personas}{c.seguro_nombre ? ` · ${c.seguro_nombre}` : ""}</p></div>
            <div><p className="text-slate-500">Total cotizado</p><p className="font-medium">{dinero(c.total)}</p><p className="text-xs text-slate-500">Válida hasta {fecha(c.vigencia_hasta)}</p></div>
          </Tarjeta>

          {motivo ? (
            <Bloqueo motivo={motivo} cotizacion={c} recargarClientes={clientes.recargar} comprobando={clientes.cargando} />
          ) : !preparado ? (
            <p className="text-sm text-slate-500">Preparando el formulario...</p>
          ) : (
            <form noValidate onSubmit={confirmar} className="grid gap-6 lg:grid-cols-[1fr_22rem]">
              <div className="space-y-5">
                {mensaje && <Alerta tipo="error">{mensaje}</Alerta>}
                <Tarjeta className="grid gap-3 sm:grid-cols-2">
                  <Campo
                    como="select" name="salida" etiqueta="Fecha de salida" required value={salidaId} error={errores.salida}
                    onChange={(e) => {
                      setSalidaId(e.target.value);
                      quitarErrores(["salida"]);
                    }}
                  >
                    <option value="">Seleccione...</option>
                    {salidas.map((s) => (
                      <option key={s.id} value={s.id} disabled={s.cupos_disponibles < c.num_personas}>
                        {fecha(s.fecha_salida)} · {s.cupos_disponibles} cupos{s.cupos_disponibles < c.num_personas ? " (insuficientes)" : ""}
                      </option>
                    ))}
                  </Campo>
                  {grupal && (
                    <Campo
                      name="nombre_grupo" etiqueta="Nombre del grupo" required value={nombreGrupo} error={errores.nombre_grupo}
                      onChange={(e) => {
                        setNombreGrupo(e.target.value);
                        quitarErrores(["nombre_grupo"]);
                      }}
                    />
                  )}
                  {salidas.length === 0 && <Alerta tipo="aviso" className="sm:col-span-2">El paquete no tiene salidas disponibles. Agregue una en "Salidas y cupos".</Alerta>}
                </Tarjeta>
                {viajeros.map((v, i) => (
                  <FichaViajero key={i} indice={i} viajero={v} errores={errores} seguros={p.seguros} onCambiar={(cambios) => actualizar(i, cambios)} onSeguro={(sid) => alternarSeguro(i, sid)} />
                ))}
              </div>
              <aside className="lg:sticky lg:top-20 lg:h-fit">
                <Tarjeta className="space-y-3">
                  <h2 className="text-lg font-bold text-slate-800">Valor de la reserva</h2>
                  <ResumenPrecio calculo={calculo} personas={viajeros.length} />
                  {calculo && Number(calculo.total) !== Number(c.total) && (
                    <p className="text-xs text-amber-700">El total cotizado fue {dinero(c.total)}. La diferencia se debe a cambios en ofertas, tarifas o seguros elegidos.</p>
                  )}
                  <Boton type="submit" tamano="lg" className="w-full" cargando={enviando}>Crear reserva</Boton>
                  <p className="text-xs text-slate-500">La reserva queda a nombre de {c.nombre_cliente}, pendiente de pago, y la cotización pasa a "Convertida en reserva".</p>
                </Tarjeta>
              </aside>
            </form>
          )}
        </div>
      )}
    </EstadoCarga>
  );
}
