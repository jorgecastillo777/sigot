import pytest


def preguntar(api, mensaje):
    respuesta = api.post("/api/v1/chatbot/mensaje/", {"mensaje": mensaje, "sesion": "prueba"}, format="json")
    assert respuesta.status_code == 200, respuesta.data
    return respuesta.data


@pytest.mark.parametrize(
    "mensaje, intencion",
    [
        ("Hola, buenas tardes", "saludo"),
        ("¿Qué ofertas tienen?", "ofertas"),
        ("Quiero conocer CALI", "destino"),
        ("¿Cómo puedo cancelar mi reserva?", "faq"),
        ("¿Cuánto cuesta el plan Buga y Lago Calima?", "paquete"),
        ("¿Qué seguros ofrecen?", "seguros"),
        ("Muéstrame paquetes baratos", "paquetes"),
        ("¿Cómo reservo?", "reservar"),
        ("asdfghjkl", "desconocida"),
    ],
)
def test_intenciones_del_chatbot(api, mensaje, intencion):
    assert preguntar(api, mensaje)["intencion"] == intencion


def test_respuestas_con_datos_reales_y_tarjetas(api):
    destino = preguntar(api, "quiero ir a cali")
    assert destino["tarjetas"][0]["titulo"] == "Santiago de Cali"
    assert any(t["tipo"] == "paquete" for t in destino["tarjetas"])
    paquete = preguntar(api, "precio de buga y lago calima")
    assert "$ " in paquete["respuesta"] and paquete["tarjetas"][0]["ruta"].startswith("/paquetes/")


def test_contacto_por_whatsapp(api, settings):
    settings.SIGOT = {**settings.SIGOT, "WHATSAPP_CONTACTO": "573001234567"}
    datos = preguntar(api, "Quiero hablar con un asesor")
    assert datos["intencion"] == "asesor" and datos["whatsapp_url"].startswith("https://wa.me/573001234567")


def test_faqs_y_conversaciones(api, cliente_api, admin_api):
    assert api.get("/api/v1/chatbot/preguntas/").status_code == 200
    nueva = {"pregunta": "¿Tienen planes a Cali?", "respuesta": "Pronto.", "palabras_clave": "cali, salsa"}
    assert cliente_api.post("/api/v1/chatbot/preguntas/", nueva, format="json").status_code == 403
    assert admin_api.post("/api/v1/chatbot/preguntas/", nueva, format="json").status_code == 201
    preguntar(api, "hola")
    conversaciones = admin_api.get("/api/v1/chatbot/conversaciones/")
    assert conversaciones.status_code == 200 and conversaciones.data["count"] >= 1
    assert cliente_api.get("/api/v1/chatbot/conversaciones/").status_code == 403
