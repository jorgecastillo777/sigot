"""
Integración con Wompi (Web Checkout).

1. El backend crea la referencia y la firma de integridad: SHA-256 de
   "<referencia><monto_en_centavos><moneda><secreto_de_integridad>".
2. El frontend redirige al cliente a https://checkout.wompi.co/p/?...
3. Wompi devuelve al cliente a FRONTEND_URL/pagos/resultado?id=<transaccion>, y el backend
   consulta la transacción en la API de Wompi para confirmar el estado real.
4. Además, Wompi envía el evento transaction.updated al webhook; se verifica su checksum:
   SHA-256 de los valores de signature.properties + timestamp + secreto de eventos.
"""

import hashlib
import hmac
from urllib.parse import urlencode

import requests
from django.conf import settings


def configuracion():
    return settings.WOMPI


def esta_configurado():
    datos = configuracion()
    return bool(datos["PUBLIC_KEY"] and datos["INTEGRITY_SECRET"])


def firma_integridad(referencia, monto_centavos, moneda="COP"):
    cadena = f"{referencia}{monto_centavos}{moneda}{configuracion()['INTEGRITY_SECRET']}"
    return hashlib.sha256(cadena.encode("utf-8")).hexdigest()


def url_checkout(pago, cliente, url_retorno):
    parametros = {
        "public-key": configuracion()["PUBLIC_KEY"],
        "currency": pago.moneda,
        "amount-in-cents": pago.monto_centavos,
        "reference": pago.referencia,
        "signature:integrity": firma_integridad(pago.referencia, pago.monto_centavos, pago.moneda),
        "redirect-url": url_retorno,
        "customer-data:email": cliente.email,
        "customer-data:full-name": cliente.nombre_completo,
    }
    return f"{configuracion()['CHECKOUT_URL']}?{urlencode(parametros)}"


def consultar_transaccion(transaccion_id):
    """Consulta el estado real de una transacción en la API de Wompi."""
    encabezados = {}
    if configuracion()["PRIVATE_KEY"]:
        encabezados["Authorization"] = f"Bearer {configuracion()['PRIVATE_KEY']}"
    respuesta = requests.get(
        f"{configuracion()['API_URL']}/transactions/{transaccion_id}", headers=encabezados, timeout=15
    )
    respuesta.raise_for_status()
    return respuesta.json()["data"]


def _valor_en_ruta(datos, ruta):
    for parte in ruta.split("."):
        datos = datos.get(parte) if isinstance(datos, dict) else None
    return datos


def evento_valido(evento):
    secreto = configuracion()["EVENTS_SECRET"]
    firma = evento.get("signature") or {}
    if not secreto or not firma.get("checksum"):
        return False
    valores = "".join(
        str(_valor_en_ruta(evento.get("data", {}), propiedad)) for propiedad in firma.get("properties", [])
    )
    cadena = f"{valores}{evento.get('timestamp', '')}{secreto}"
    calculado = hashlib.sha256(cadena.encode("utf-8")).hexdigest()
    return hmac.compare_digest(calculado.upper(), str(firma["checksum"]).upper())
