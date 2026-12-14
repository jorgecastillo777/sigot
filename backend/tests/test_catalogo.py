from apps.destinos.models import Destino
from apps.paquetes.models import Paquete
from apps.servicios.models import Hotel


def nombres(respuesta):
    return {p["nombre"] for p in respuesta.data["results"]}


def test_visitante_ve_solo_paquetes_publicados(api):
    respuesta = api.get("/api/v1/paquetes/?page_size=50")
    assert respuesta.status_code == 200
    assert "Cali Salsa y Sabor" in nombres(respuesta)
    assert "Lago Calima Express (borrador)" not in nombres(respuesta)
    borrador = Paquete.objects.get(nombre__contains="borrador")
    assert api.get(f"/api/v1/paquetes/{borrador.id}/").status_code == 404


def test_filtros_y_busqueda_de_paquetes(api):
    destino = Destino.objects.get(nombre="Roldanillo")
    assert nombres(api.get(f"/api/v1/paquetes/?destino={destino.id}")) == {"Parapente en Roldanillo"}
    baratos = api.get("/api/v1/paquetes/?precio_max=1000000&page_size=50").data["results"]
    assert baratos and all(p["precio_persona"] <= 1000000 for p in baratos)
    assert "Ruta del Café y sabores de Ginebra" in nombres(api.get("/api/v1/paquetes/?search=cafe"))


def test_detalle_de_paquete_con_oferta_e_itinerario(api):
    paquete = Paquete.objects.get(nombre="Cali Salsa y Sabor")
    datos = api.get(f"/api/v1/paquetes/{paquete.id}/").data
    assert datos["precio_final"] == 1096500  # 1.290.000 con 15 % de descuento
    assert datos["oferta"]["etiqueta"] == "-15%"
    assert len(datos["itinerario"]["dias"]) == paquete.duracion_dias
    assert all(s["fecha_salida"] for s in datos["salidas"])


def test_catalogo_publico_y_ofertas_vigentes(api):
    for ruta in [
        "/api/v1/destinos/",
        "/api/v1/categorias/",
        "/api/v1/hoteles/",
        "/api/v1/actividades/",
        "/api/v1/seguros/",
        "/api/v1/ofertas/vigentes/",
        "/api/v1/paquetes/destacados/",
    ]:
        assert api.get(ruta).status_code == 200, ruta
    titulos = {o["titulo"] for o in api.get("/api/v1/ofertas/vigentes/").data}
    assert "Temporada de ballenas -15%" in titulos and "Black Friday -20%" not in titulos


def test_visitante_y_cliente_no_pueden_modificar_catalogo(api, cliente_api):
    datos = {
        "nombre": "Destino X",
        "categoria": 1,
        "descripcion_corta": "x",
        "descripcion": "x",
        "ciudad": "x",
        "departamento": "x",
    }
    assert api.post("/api/v1/destinos/", datos, format="json").status_code == 401
    assert cliente_api.post("/api/v1/destinos/", datos, format="json").status_code == 403


def nuevo_paquete(**cambios):
    destino = Destino.objects.get(nombre="Santiago de Cali")
    hotel = Hotel.objects.get(destino=destino)
    return {
        "nombre": "Cali Romántica",
        "descripcion_corta": "Plan en pareja",
        "descripcion": "Plan en pareja por Cali",
        "precio_persona": 2100000,
        "duracion_dias": 3,
        "noches": 2,
        "destinos": [destino.id],
        "hoteles": [{"hotel": hotel.id, "noches": 2}],
        "estado": "PUBLICADO",
        **cambios,
    }


def test_operador_crea_paquete_con_validaciones(operador_api):
    respuesta = operador_api.post("/api/v1/paquetes/", nuevo_paquete(noches=5), format="json")
    assert respuesta.status_code == 400 and respuesta.data["errores"]
    respuesta = operador_api.post("/api/v1/paquetes/", nuevo_paquete(), format="json")
    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data["operador"]["razon_social"] == "Pacífico Travel S.A.S."
    mios = operador_api.get("/api/v1/paquetes/?mios=true&page_size=50")
    assert "Cali Romántica" in nombres(mios) and "Buga y Lago Calima" not in nombres(mios)


def test_operador_no_edita_paquetes_ajenos(operador_api):
    ajeno = Paquete.objects.get(nombre="Buga y Lago Calima")
    respuesta = operador_api.patch(f"/api/v1/paquetes/{ajeno.id}/", {"precio_persona": 1}, format="json")
    assert respuesta.status_code == 403


def test_itinerario_valida_cruces_de_horario(operador_api, otro_operador_api):
    paquete = Paquete.objects.get(nombre="Cali Salsa y Sabor")
    dias = [
        {
            "numero_dia": 1,
            "titulo": "Llegada",
            "items": [
                {"hora_inicio": "09:00", "duracion_minutos": 120, "titulo": "Traslado"},
                {"hora_inicio": "10:00", "duracion_minutos": 60, "titulo": "Almuerzo"},
            ],
        }
    ]
    ruta = f"/api/v1/paquetes/{paquete.id}/itinerario/"
    assert operador_api.put(ruta, {"dias": dias}, format="json").status_code == 400
    dias[0]["items"][1]["hora_inicio"] = "12:00"
    assert otro_operador_api.put(ruta, {"dias": dias}, format="json").status_code == 403
    respuesta = operador_api.put(ruta, {"dias": dias}, format="json")
    assert respuesta.status_code == 200, respuesta.data
    assert respuesta.data["dias"][0]["items"][0]["hora_fin"] == "11:00:00"
