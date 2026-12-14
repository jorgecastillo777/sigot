import { CheckCircle2, Clock, XCircle } from "lucide-react";
import { useSearchParams, Link } from "react-router";

import { Boton, EstadoCarga, Tarjeta } from "../components/ui";
import { useApi } from "../hooks/useApi";
import { dinero } from "../utils/formato";

const ESTADOS = {
  APROBADO: [CheckCircle2, "text-emerald-600", "¡Pago aprobado!", "Tu reserva quedó pagada. Te enviamos la confirmación por correo."],
  PENDIENTE: [Clock, "text-amber-500", "Pago en proceso", "La entidad aún no confirma el pago. Consulta de nuevo en unos minutos."],
  RECHAZADO: [XCircle, "text-red-600", "Pago rechazado", "El pago no fue aprobado. Puedes intentarlo de nuevo con otro medio."],
  ERROR: [XCircle, "text-red-600", "No se pudo procesar el pago", "Ocurrió un problema con la transacción. Intenta de nuevo."],
  ANULADO: [XCircle, "text-slate-500", "Pago anulado", "La transacción fue anulada."],
};

export default function PagoResultado() {
  const [params] = useSearchParams();
  const id = params.get("id");
  const { datos: pago, cargando, error, recargar } = useApi(id ? "/pagos/verificar/" : null, { id });
  const [Icono, color, titulo, texto] = ESTADOS[pago?.estado] || ESTADOS.PENDIENTE;

  return (
    <div className="mx-auto max-w-lg px-4 py-16">
      {!id ? (
        <Tarjeta className="text-center">No se recibió el identificador del pago.</Tarjeta>
      ) : (
        <EstadoCarga cargando={cargando} error={error} recargar={recargar}>
          {pago && (
            <Tarjeta className="space-y-3 text-center">
              <Icono className={`mx-auto size-14 ${color}`} />
              <h1 className="text-2xl font-bold text-slate-800">{titulo}</h1>
              <p className="text-slate-600">{texto}</p>
              <p className="text-sm text-slate-500">Reserva {pago.reserva_codigo} · {dinero(pago.monto)} · Ref. {pago.referencia}</p>
              <div className="flex justify-center gap-2 pt-2">
                {pago.estado === "PENDIENTE" && <Boton variante="secundario" onClick={recargar}>Consultar de nuevo</Boton>}
                <Link to={`/panel/reservas/${pago.reserva}`} className="rounded-lg bg-teal-700 px-4 py-2 font-medium text-white hover:bg-teal-800">Ver mi reserva</Link>
              </div>
            </Tarjeta>
          )}
        </EstadoCarga>
      )}
    </div>
  );
}
