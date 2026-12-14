import { CreditCard, FileDown, MessageCircle, ShieldCheck } from "lucide-react";
import { useState } from "react";
import { Link, useLocation, useParams } from "react-router";

import api, { descargarArchivo, mensajeError } from "../../api/cliente";
import { Alerta, Boton, Campo, EstadoCarga, Insignia, Modal, Tarjeta } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import { useApi } from "../../hooks/useApi";
import { NOMBRES_ESTADO, dinero, fecha, fechaHora } from "../../utils/formato";

export default function ReservaDetalle() {
  const { id } = useParams();
  const { state } = useLocation();
  const { esCliente } = useAuth();
  const { datos: r, cargando, error, recargar } = useApi(`/reservas/${id}/`);
  const [cambio, setCambio] = useState(null);
  const [comentario, setComentario] = useState("");
  const textoCreada = state?.cotizacion
    ? `Reserva creada desde la cotización ${state.cotizacion}. Los cupos quedaron apartados y el cliente recibió la confirmación por correo.`
    : esCliente
      ? "¡Reserva creada! Tus cupos quedaron apartados. Ya puedes pagarla en línea."
      : "Reserva registrada a nombre del cliente. Los cupos quedaron apartados y el cliente recibió la confirmación por correo.";
  const [proceso, setProceso] = useState({ cargando: null, mensaje: state?.creada ? { tipo: "exito", texto: textoCreada } : null });

  const ejecutar = async (clave, accion) => {
    setProceso({ cargando: clave, mensaje: null });
    try {
      await accion();
      setProceso({ cargando: null, mensaje: null });
    } catch (e) {
      setProceso({ cargando: null, mensaje: { tipo: "error", texto: mensajeError(e) } });
    }
  };
  const pagar = () =>
    ejecutar("pagar", async () => {
      const { data } = await api.post("/pagos/iniciar/", { reserva: r.id });
      window.location.assign(data.checkout_url);
    });
  const cambiarEstado = () =>
    ejecutar("estado", async () => {
      await api.post(`/reservas/${r.id}/cambiar-estado/`, { estado: cambio, comentario });
      setCambio(null);
      setComentario("");
      recargar();
    });

  return (
    <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
      {r && (
        <div className="space-y-6">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <Link to="/panel/reservas" className="text-sm text-teal-700 hover:underline">← Reservas</Link>
              <h1 className="mt-1 flex flex-wrap items-center gap-3 text-2xl font-bold text-slate-800">
                {r.codigo} <Insignia valor={r.estado} texto={r.estado_display} />
              </h1>
              <p className="text-slate-500">{r.paquete.nombre} · Reserva {r.tipo_display.toLowerCase()}{r.nombre_grupo ? ` "${r.nombre_grupo}"` : ""}</p>
            </div>
            <div className="flex flex-wrap gap-2">
              {esCliente && r.puede_pagarse && (
                <Boton variante="acento" cargando={proceso.cargando === "pagar"} onClick={pagar}><CreditCard className="size-4" /> Pagar en línea</Boton>
              )}
              {r.acciones.map((estado) => (
                <Boton key={estado} variante={estado === "CANCELADA" ? "peligro" : "secundario"} onClick={() => setCambio(estado)}>{NOMBRES_ESTADO[estado] || estado}</Boton>
              ))}
              <Boton variante="secundario" onClick={() => ejecutar("pdf", () => descargarArchivo(`/reservas/${r.id}/comprobante/`, {}, `${r.codigo}.pdf`))} cargando={proceso.cargando === "pdf"}>
                <FileDown className="size-4" /> Comprobante
              </Boton>
            </div>
          </div>
          {proceso.mensaje && <Alerta tipo={proceso.mensaje.tipo}>{proceso.mensaje.texto}</Alerta>}

          <div className="grid gap-6 lg:grid-cols-3">
            <div className="space-y-6 lg:col-span-2">
              <Tarjeta>
                <h2 className="mb-3 font-semibold text-slate-800">Viaje</h2>
                <dl className="grid gap-3 text-sm sm:grid-cols-2">
                  <div><dt className="text-slate-500">Paquete</dt><dd className="font-medium"><Link to={`/paquetes/${r.paquete.id}`} className="hover:text-teal-700">{r.paquete.nombre}</Link></dd></div>
                  <div><dt className="text-slate-500">Operador</dt><dd className="font-medium">{r.paquete.operador}</dd></div>
                  <div><dt className="text-slate-500">Salida</dt><dd className="font-medium">{fecha(r.salida.fecha_salida)}</dd></div>
                  <div><dt className="text-slate-500">Regreso</dt><dd className="font-medium">{fecha(r.salida.fecha_regreso)}</dd></div>
                  <div><dt className="text-slate-500">Cliente</dt><dd className="font-medium">{r.cliente.nombre_completo} · {r.cliente.email}</dd></div>
                  <div><dt className="text-slate-500">Creada</dt><dd className="font-medium">{fechaHora(r.creado)}</dd></div>
                </dl>
                {r.observaciones && <p className="mt-3 rounded-lg bg-slate-50 p-3 text-sm text-slate-600">{r.observaciones}</p>}
                {r.paquete.whatsapp_url && (
                  <a href={r.paquete.whatsapp_url} target="_blank" rel="noreferrer" className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-emerald-600 hover:underline">
                    <MessageCircle className="size-4" /> Contactar al operador por WhatsApp
                  </a>
                )}
              </Tarjeta>
              <Tarjeta>
                <h2 className="mb-3 font-semibold text-slate-800">Viajeros ({r.num_personas})</h2>
                <ul className="divide-y divide-slate-100">
                  {r.viajeros.map((v) => (
                    <li key={v.id} className="flex flex-col gap-1 py-3 sm:flex-row sm:items-center sm:justify-between">
                      <div>
                        <p className="font-medium">{v.nombres} {v.apellidos} {v.es_titular && <span className="ml-1 rounded bg-teal-50 px-1.5 py-0.5 text-xs text-teal-700">Titular</span>}</p>
                        <p className="text-xs text-slate-500">{v.tipo_documento} {v.numero_documento}{v.email ? ` · ${v.email}` : ""}</p>
                      </div>
                      {v.seguros.map((s) => (
                        <span key={s.id} className="inline-flex items-center gap-1 text-xs text-slate-600"><ShieldCheck className="size-3.5 text-teal-700" /> {s.nombre} ({dinero(s.costo_aplicado)})</span>
                      ))}
                    </li>
                  ))}
                </ul>
              </Tarjeta>
            </div>
            <div className="space-y-6">
              <Tarjeta>
                <h2 className="mb-3 font-semibold text-slate-800">Valores</h2>
                <dl className="space-y-2 text-sm">
                  <div className="flex justify-between"><dt className="text-slate-500">{dinero(r.precio_persona)} × {r.num_personas}</dt><dd>{dinero(r.subtotal)}</dd></div>
                  {Number(r.descuento) > 0 && <div className="flex justify-between text-emerald-700"><dt>Descuento{r.oferta_titulo ? ` (${r.oferta_titulo})` : ""}</dt><dd>-{dinero(r.descuento)}</dd></div>}
                  {Number(r.total_seguros) > 0 && <div className="flex justify-between"><dt className="text-slate-500">Seguros</dt><dd>{dinero(r.total_seguros)}</dd></div>}
                  <div className="flex justify-between border-t border-slate-200 pt-2 text-lg font-extrabold"><dt>Total</dt><dd>{dinero(r.total)}</dd></div>
                </dl>
              </Tarjeta>
              <Tarjeta>
                <h2 className="mb-3 font-semibold text-slate-800">Pagos</h2>
                {r.pagos.length ? (
                  <ul className="space-y-2 text-sm">
                    {r.pagos.map((p) => (
                      <li key={p.id} className="flex items-center justify-between gap-2">
                        <span>{p.proveedor_display} · {dinero(p.monto)}<br /><span className="text-xs text-slate-500">{fechaHora(p.creado)}</span></span>
                        <Insignia valor={p.estado} texto={p.estado_display} />
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-slate-500">Sin pagos registrados.</p>
                )}
              </Tarjeta>
              <Tarjeta>
                <h2 className="mb-3 font-semibold text-slate-800">Historial</h2>
                <ol className="space-y-3 border-l-2 border-slate-200 pl-4 text-sm">
                  {r.historial.map((h, i) => (
                    <li key={i}>
                      <p className="font-medium">{h.estado_nuevo_display}</p>
                      <p className="text-xs text-slate-500">{fechaHora(h.fecha)} · {h.usuario}</p>
                      {h.comentario && <p className="text-xs text-slate-600">{h.comentario}</p>}
                    </li>
                  ))}
                </ol>
              </Tarjeta>
            </div>
          </div>

          <Modal abierto={cambio !== null} titulo={NOMBRES_ESTADO[cambio] || "Cambiar estado"} onCerrar={() => setCambio(null)}>
            <div className="space-y-4">
              <p className="text-sm text-slate-600">
                {cambio === "CANCELADA" ? "Los cupos se liberarán y la reserva no podrá reactivarse." : `La reserva pasará a estado ${cambio?.toLowerCase()}.`} Se notificará al cliente por correo.
              </p>
              {proceso.mensaje?.tipo === "error" && <Alerta tipo="error">{proceso.mensaje.texto}</Alerta>}
              <Campo como="textarea" name="comentario" etiqueta="Comentario (opcional)" maxLength={255} value={comentario} onChange={(e) => setComentario(e.target.value)} />
              <div className="flex justify-end gap-2">
                <Boton variante="secundario" onClick={() => setCambio(null)}>Volver</Boton>
                <Boton variante={cambio === "CANCELADA" ? "peligro" : "primario"} cargando={proceso.cargando === "estado"} onClick={cambiarEstado}>Confirmar</Boton>
              </div>
            </div>
          </Modal>
        </div>
      )}
    </EstadoCarga>
  );
}
