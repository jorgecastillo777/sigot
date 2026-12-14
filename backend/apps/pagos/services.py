import logging

from django.db import transaction

from apps.reservas import services as reservas_services
from apps.reservas.models import Reserva

from .models import Pago

logger = logging.getLogger("sigot.pagos")

ESTADOS_WOMPI = {
    "APPROVED": Pago.APROBADO,
    "DECLINED": Pago.RECHAZADO,
    "VOIDED": Pago.ANULADO,
    "ERROR": Pago.ERROR,
    "PENDING": Pago.PENDIENTE,
}


@transaction.atomic
def aplicar_transaccion(transaccion):
    """Actualiza el pago (y la reserva si fue aprobado) con los datos de una transacción de Wompi. Es idempotente."""
    pago = (
        Pago.objects.select_for_update()
        .select_related("reserva")
        .filter(referencia=transaccion.get("reference"))
        .first()
    )
    if pago is None:
        logger.warning("Transacción con referencia desconocida: %s", transaccion.get("reference"))
        return None
    nuevo_estado = ESTADOS_WOMPI.get(transaccion.get("status"), Pago.ERROR)
    if nuevo_estado == Pago.APROBADO and int(transaccion.get("amount_in_cents") or 0) != pago.monto_centavos:
        logger.error("El monto de la transacción %s no coincide con el pago %s", transaccion.get("id"), pago.referencia)
        nuevo_estado = Pago.ERROR
    estado_anterior = pago.estado
    pago.estado = nuevo_estado
    pago.transaccion_id = transaccion.get("id") or pago.transaccion_id
    pago.metodo_pago = transaccion.get("payment_method_type") or pago.metodo_pago
    pago.respuesta = transaccion
    pago.save()

    reserva = pago.reserva
    if nuevo_estado == Pago.APROBADO and estado_anterior != Pago.APROBADO:
        if reserva.estado in (Reserva.PENDIENTE, Reserva.CONFIRMADA):
            reservas_services.cambiar_estado(
                reserva,
                Reserva.PAGADA,
                usuario=None,
                comentario=f"Pago en línea aprobado (Wompi {pago.transaccion_id})",
            )
        else:
            logger.error(
                "Pago aprobado para la reserva %s en estado %s: revisar reembolso.", reserva.codigo, reserva.estado
            )
    return pago
