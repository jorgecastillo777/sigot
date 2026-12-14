import hashlib
from urllib.parse import parse_qs, urlparse

import pytest

from apps.pagos import wompi
from apps.pagos.models import Pago
from apps.paquetes.models import SalidaPaquete
from apps.reservas.models import Reserva

WOMPI_PRUEBA = {
    "PUBLIC_KEY": "pub_test_abc123",
    "PRIVATE_KEY": "prv_test_abc123",
    "INTEGRITY_SECRET": "test_integrity_secreto",
    "EVENTS_SECRET": "test_events_secreto",
    "CHECKOUT_URL": "https://checkout.wompi.co/p/",
    "API_URL": "https://sandbox.wompi.co/v1",
}


@pytest.fixture
def con_wompi(settings):
    settings.WOMPI = WOMPI_PRUEBA


@pytest.fixture
def reserva(cliente_api):
    salida = (
        SalidaPaquete.objects.filter(paquete__nombre="El Cerrito y la ruta de María").order_by("-fecha_salida").first()
    )
    viajeros = [{"nombres": "Ana", "apellidos": "Pago", "tipo_documento": "CC", "numero_documento": "12345678"}]
    respuesta = cliente_api.post(
        "/api/v1/reservas/", {"salida": salida.id, "num_personas": 1, "viajeros": viajeros}, format="json"
    )
    assert respuesta.status_code == 201, respuesta.data
    return Reserva.objects.get(pk=respuesta.data["id"])


def evento(pago, estado="APPROVED", secreto=WOMPI_PRUEBA["EVENTS_SECRET"], monto=None):
    transaccion = {
        "id": "12345-1700000000-00001",
        "amount_in_cents": monto or pago.monto_centavos,
        "reference": pago.referencia,
        "status": estado,
        "payment_method_type": "CARD",
        "currency": "COP",
    }
    propiedades = ["transaction.id", "transaction.status", "transaction.amount_in_cents"]
    timestamp = 1700000000
    cadena = f"{transaccion['id']}{transaccion['status']}{transaccion['amount_in_cents']}{timestamp}{secreto}"
    return {
        "event": "transaction.updated",
        "data": {"transaction": transaccion},
        "environment": "test",
        "signature": {"properties": propiedades, "checksum": hashlib.sha256(cadena.encode()).hexdigest().upper()},
        "timestamp": timestamp,
        "sent_at": "2026-12-12T10:00:00.000Z",
    }


def test_firma_de_integridad(con_wompi):
    esperado = hashlib.sha256(b"SIGOT-1150000COPtest_integrity_secreto").hexdigest()
    assert wompi.firma_integridad("SIGOT-1", 150000) == esperado


def test_pago_sin_configurar_responde_503(cliente_api, reserva, settings):
    settings.WOMPI = {**WOMPI_PRUEBA, "PUBLIC_KEY": "", "INTEGRITY_SECRET": ""}
    assert cliente_api.post("/api/v1/pagos/iniciar/", {"reserva": reserva.id}, format="json").status_code == 503


def test_iniciar_pago_genera_checkout_firmado(cliente_api, otro_cliente_api, reserva, con_wompi):
    assert otro_cliente_api.post("/api/v1/pagos/iniciar/", {"reserva": reserva.id}, format="json").status_code == 404
    respuesta = cliente_api.post("/api/v1/pagos/iniciar/", {"reserva": reserva.id}, format="json")
    assert respuesta.status_code == 201, respuesta.data
    url = urlparse(respuesta.data["checkout_url"])
    parametros = {k: v[0] for k, v in parse_qs(url.query).items()}
    pago = Pago.objects.get(pk=respuesta.data["pago"]["id"])
    assert url.netloc == "checkout.wompi.co"
    assert parametros["amount-in-cents"] == str(pago.monto_centavos) == str(int(reserva.total * 100))
    assert parametros["currency"] == "COP" and parametros["reference"] == pago.referencia
    assert parametros["signature:integrity"] == wompi.firma_integridad(pago.referencia, pago.monto_centavos)


def test_webhook_aprobado_marca_reserva_pagada(
    api, cliente_api, reserva, con_wompi, django_capture_on_commit_callbacks
):
    pago_id = cliente_api.post("/api/v1/pagos/iniciar/", {"reserva": reserva.id}, format="json").data["pago"]["id"]
    pago = Pago.objects.get(pk=pago_id)
    with django_capture_on_commit_callbacks(execute=True):
        respuesta = api.post("/api/v1/pagos/webhook/wompi/", evento(pago), format="json")
    assert respuesta.status_code == 200
    pago.refresh_from_db()
    reserva.refresh_from_db()
    assert pago.estado == Pago.APROBADO and reserva.estado == Reserva.PAGADA
    # Reenvío del mismo evento: idempotente
    assert api.post("/api/v1/pagos/webhook/wompi/", evento(pago), format="json").status_code == 200
    assert reserva.historial.filter(estado_nuevo=Reserva.PAGADA).count() == 1


def test_webhook_con_firma_invalida_o_monto_distinto(api, cliente_api, reserva, con_wompi):
    pago = Pago.objects.get(
        pk=cliente_api.post("/api/v1/pagos/iniciar/", {"reserva": reserva.id}, format="json").data["pago"]["id"]
    )
    assert api.post("/api/v1/pagos/webhook/wompi/", evento(pago, secreto="otro"), format="json").status_code == 401
    api.post("/api/v1/pagos/webhook/wompi/", evento(pago, monto=100), format="json")
    pago.refresh_from_db()
    reserva.refresh_from_db()
    assert pago.estado == Pago.ERROR and reserva.estado == Reserva.PENDIENTE


def test_verificar_pago_rechazado_al_volver_del_checkout(cliente_api, reserva, con_wompi, monkeypatch):
    pago = Pago.objects.get(
        pk=cliente_api.post("/api/v1/pagos/iniciar/", {"reserva": reserva.id}, format="json").data["pago"]["id"]
    )
    transaccion = evento(pago, estado="DECLINED")["data"]["transaction"]
    monkeypatch.setattr(wompi, "consultar_transaccion", lambda transaccion_id: transaccion)
    respuesta = cliente_api.get(f"/api/v1/pagos/verificar/?id={transaccion['id']}")
    assert respuesta.status_code == 200 and respuesta.data["estado"] == Pago.RECHAZADO
    reserva.refresh_from_db()
    assert reserva.estado == Reserva.PENDIENTE
