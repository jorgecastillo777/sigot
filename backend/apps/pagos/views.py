import logging
import secrets

import requests
from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.comun.permissions import es_admin, operador_de, tiene_permiso
from apps.reservas.models import Reserva

from . import wompi
from .models import Pago
from .serializers import EventoWompiSerializer, IniciarPagoSerializer, PagoSerializer
from .services import aplicar_transaccion

logger = logging.getLogger("sigot.pagos")


def puede_ver_pago(usuario, pago):
    paquete = pago.reserva.salida.paquete
    return (
        es_admin(usuario)
        or pago.reserva.cliente_id == usuario.id
        or (tiene_permiso(usuario, "reservas.gestionar") and paquete.operador == operador_de(usuario))
    )


class IniciarPagoView(APIView):
    """El cliente inicia el pago de su reserva: devuelve la URL del checkout de Wompi."""

    permission_classes = [IsAuthenticated]
    serializer_class = IniciarPagoSerializer

    def post(self, request):
        serializer = IniciarPagoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reserva = get_object_or_404(
            Reserva.objects.select_related("salida"), pk=serializer.validated_data["reserva"], cliente=request.user
        )
        if not wompi.esta_configurado():
            return Response(
                {"detail": "La pasarela de pagos aún no está configurada. Contacte al operador.", "errores": None},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        if not reserva.puede_pagarse:
            return Response({"detail": "Esta reserva no se puede pagar en línea.", "errores": None}, status=400)
        if reserva.pagos.filter(estado=Pago.APROBADO).exists():
            return Response({"detail": "Esta reserva ya tiene un pago aprobado.", "errores": None}, status=400)
        pago = Pago.objects.create(
            reserva=reserva,
            referencia=f"{reserva.codigo}-{secrets.token_hex(3).upper()}",
            monto_centavos=int(reserva.total * 100),
        )
        url = wompi.url_checkout(pago, request.user, f"{settings.FRONTEND_URL}/pagos/resultado")
        return Response({"pago": PagoSerializer(pago).data, "checkout_url": url}, status=status.HTTP_201_CREATED)


class VerificarPagoView(APIView):
    """Wompi devuelve al cliente con ?id=<transacción>; aquí se consulta y aplica el estado real."""

    permission_classes = [IsAuthenticated]
    serializer_class = PagoSerializer

    def get(self, request):
        transaccion_id = request.query_params.get("id")
        if not transaccion_id:
            return Response({"detail": "Falta el identificador de la transacción.", "errores": None}, status=400)
        try:
            transaccion = wompi.consultar_transaccion(transaccion_id)
        except requests.RequestException:
            logger.exception("No se pudo consultar la transacción %s", transaccion_id)
            return Response(
                {"detail": "No fue posible consultar el pago en este momento. Intente de nuevo.", "errores": None},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        pago = aplicar_transaccion(transaccion)
        if pago is None or not puede_ver_pago(request.user, pago):
            return Response({"detail": "Pago no encontrado.", "errores": None}, status=404)
        return Response(PagoSerializer(pago).data)


class WebhookWompiView(APIView):
    """Recibe los eventos de Wompi (configure esta URL en el panel de Wompi)."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = EventoWompiSerializer

    def post(self, request):
        evento = request.data if isinstance(request.data, dict) else {}
        if not wompi.evento_valido(evento):
            logger.warning("Evento de Wompi con firma inválida")
            return Response({"detail": "Firma inválida.", "errores": None}, status=status.HTTP_401_UNAUTHORIZED)
        if evento.get("event") == "transaction.updated":
            aplicar_transaccion((evento.get("data") or {}).get("transaction") or {})
        return Response({"recibido": True})


class PagoViewSet(viewsets.ReadOnlyModelViewSet):
    """Historial de pagos según el rol."""

    serializer_class = PagoSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["estado", "proveedor", "reserva"]
    search_fields = ["referencia", "reserva__codigo", "transaccion_id"]
    ordering_fields = ["creado"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Pago.objects.none()
        consulta = Pago.objects.select_related("reserva__salida__paquete__operador")
        usuario = self.request.user
        if es_admin(usuario):
            return consulta
        operador = operador_de(usuario)
        if operador and tiene_permiso(usuario, "reservas.gestionar"):
            return consulta.filter(reserva__salida__paquete__operador=operador)
        return consulta.filter(reserva__cliente=usuario)
