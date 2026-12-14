"""Formularios oficiales en la web: FRM-POR-MV-02 (portafolio) y FT-TN-MV-01 (ficha técnica)."""

import pytest

from apps.turismo import servicios
from apps.turismo.models import Diligenciamiento, Municipio, PrestadorTuristico, Recorrido

pytestmark = pytest.mark.django_db
URL = "/api/v1/turismo/formularios"


def portafolio(**cambios):
    datos = {
        "numero_registro": "RNT-VALLE-777",
        "nombre_comercial": "Garzas del Cauca",
        "representante_nombre": "Ana Lucía Mosquera",
        "representante_documento": "31999888",
        "cargo_representante": "Representante legal",
        "respaldos": {
            "RNT": {"marcado": True, "identificador": "RNT-VALLE-777"},
            "AVAL_NEGOCIO_VERDE": {"marcado": True, "identificador": "AV-01"},
        },
        "canales": {"WHATSAPP": "+57 3001234567", "CORREO": "garzas@example.com", "INSTAGRAM": "@garzasdelcauca"},
        "municipio": Municipio.objects.get(codigo_dane="76318").id,
        "historia": "Familia de pescadores que hoy cuida el humedal.",
        "propuesta_valor": "Guianza local experta.",
        "recorrido_nombre": "Navegación al amanecer",
        "eslogan": "Entre garzas y memoria viva",
        "modalidad": "INDIVIDUAL",
        "descripcion": "Navegamos en canoa artesanal.",
        "momentos": ["Salida del sol", "Garzas en vuelo", "Desayuno típico"],
        "duracion_minutos": 180,
        "nivel_dificultad": "BAJO",
        "hora_inicio": "06:00",
        "hora_fin": "09:30",
        "grupo_min": 2,
        "grupo_max": 12,
        "punto_encuentro": "Muelle comunitario",
        "servicios_incluidos": {"GUIANZA": "", "HIDRATACION": ""},
        "no_incluye": "Transporte desde Cali",
        "recomendaciones": "Ropa cómoda y repelente",
        "tarifas_persona": [
            {"desde": 1, "hasta": 3, "valor": 90000},
            {"desde": 4, "hasta": 8, "valor": 75000},
            {"desde": 9, "hasta": None, "valor": 65000},
        ],
        "tarifa_grupo_especial": 55000,
        "grupo_especial_desde": 15,
        "porcentaje_anticipo": 50,
        "dias_anticipacion": 3,
        "politica_reserva": "50 % con 3 días de antelación.",
        "ofertas": {"ALIMENTACION_TRADICIONAL": "Desayunos"},
        "articulacion": "Almuerzo en finca vecina",
        "tiene_logo": True,
        "colores_marca": "Verde y azul",
        "fotos": {"PAISAJE": 5, "TURISTAS": 3},
        "autoriza_imagen": True,
        "acepta_declaracion": True,
        "firmante_nombre": "Ana Lucía Mosquera",
    }
    datos.update(cambios)
    return datos


def test_opciones_solo_para_gestores(operador_api, cliente_api):
    assert cliente_api.get(f"{URL}/opciones/").status_code == 403
    datos = operador_api.get(f"{URL}/opciones/").json()
    assert len(datos["municipios"]) == 42  # Valle del Cauca completo
    assert {r["codigo"] for r in datos["riesgos"]} >= {"CRECIENTE_TORMENTA", "PICADURAS_ALERGIAS"}


def test_portafolio_crea_todo_y_se_vuelve_a_leer(operador_api):
    respuesta = operador_api.post(f"{URL}/portafolio/", portafolio(), format="json")
    assert respuesta.status_code == 201, respuesta.json()
    ids = respuesta.json()
    assert ids["estado"] == "DILIGENCIADO"
    prestador = PrestadorTuristico.objects.get(pk=ids["prestador_id"])
    assert prestador.respaldos.count() == 2 and prestador.canales.filter(es_principal=True).count() == 1
    recorrido = Recorrido.objects.get(pk=ids["recorrido_id"])
    assert recorrido.estado.codigo == "BORRADOR" and recorrido.momentos.count() == 3
    assert servicios.cotizar(recorrido, 5).valor_por_persona == 75000

    leido = operador_api.get(f"{URL}/portafolio/", {"recorrido": recorrido.id}).json()
    assert leido["nombre_comercial"] == "Garzas del Cauca" and leido["canales"]["INSTAGRAM"] == "@garzasdelcauca"
    assert leido["fotos"] == {"PAISAJE": 5, "TURISTAS": 3} and leido["diligenciamiento"]["estado"] == "DILIGENCIADO"

    # Al volver a guardar se actualiza lo mismo (no se duplica) y se quitan los desmarcados.
    cambio = portafolio(
        prestador_id=prestador.id,
        recorrido_id=recorrido.id,
        momentos=["Solo uno"],
        respaldos={"RNT": {"marcado": True, "identificador": "RNT-VALLE-777"}},
    )
    assert operador_api.post(f"{URL}/portafolio/", cambio, format="json").status_code == 201
    assert prestador.respaldos.count() == 1 and recorrido.momentos.count() == 1
    assert Diligenciamiento.objects.filter(recorrido=recorrido).count() == 1


@pytest.mark.parametrize(
    "cambios, campo",
    [
        ({"canales": {}}, "canales"),
        ({"grupo_min": 10, "grupo_max": 4}, "grupo_max"),
        ({"hora_fin": "05:00"}, "hora_fin"),
        ({"modalidad": "ARTICULADO", "aliados": []}, "aliados"),
        (
            {"tarifas_persona": [{"desde": 1, "hasta": 5, "valor": 1}, {"desde": 4, "hasta": 8, "valor": 1}]},
            "tarifas_persona",
        ),
        ({"acepta_declaracion": True, "firmante_nombre": ""}, "firmante_nombre"),
        ({"autoriza_imagen": False}, "autoriza_imagen"),
        ({"canales": {"CORREO": "no-es-correo"}}, "canales"),
    ],
)
def test_portafolio_valida(operador_api, cambios, campo):
    respuesta = operador_api.post(f"{URL}/portafolio/", portafolio(**cambios), format="json")
    assert respuesta.status_code == 400 and campo in respuesta.json()["errores"], respuesta.json()


def test_ficha_tecnica_completa_permite_publicar(operador_api, lider, borrador):
    actual = operador_api.get(f"{URL}/ficha-tecnica/", {"recorrido": borrador.id}).json()
    assert actual["nombre_comercial"] == borrador.nombre_comercial
    datos = {
        "recorrido_id": borrador.id,
        "nombre_comercial": borrador.nombre_comercial,
        "ejes": {"AVITURISMO": "", "OTRO": "Pesca artesanal"},
        "modalidad": "INDIVIDUAL",
        "prestador_lider": lider.id,
        "punto_inicio": "Muelle",
        "punto_finalizacion": "Muelle",
        "latitud": 3.763,
        "longitud": -76.333,
        "accesos": ["PAVIMENTADO", "FLUVIAL"],
        "duracion_minutos": 120,
        "distancia_km": 3,
        "altitud_minima": 950,
        "altitud_maxima": 960,
        "desnivel": 10,
        "nivel_dificultad": "MODERADO",
        "grupo_min": 2,
        "grupo_max": 10,
        "visitantes_por_guia": 8,
        "hora_inicio": "06:00",
        "hora_fin": "09:30",
        "temporadas": ["SECA"],
        "publicos": ["FAMILIAS"],
        "edad_minima": 7,
        "relato_central": "El humedal es memoria viva.",
        "estaciones": [
            {"numero_orden": 0, "tipo": "BIENVENIDA", "nombre": "Bienvenida", "minuto_inicio": 0, "minuto_fin": 15},
            {
                "numero_orden": 1,
                "tipo": "INTERMEDIA",
                "nombre": "Espejo de agua",
                "minuto_inicio": 15,
                "minuto_fin": 60,
                "prestador_responsable": lider.id,
            },
            {"numero_orden": 4, "tipo": "CIERRE", "nombre": "Cierre", "minuto_inicio": 100, "minuto_fin": 120},
        ],
        "talento": {"GUIA_PROFESIONAL": 1},
        "equipamiento": {"BINOCULARES": ""},
        "indumentaria": "Botas",
        "servicios_incluidos": {"GUIANZA": ""},
        "no_incluye": "Transporte",
        "riesgos": {"CRECIENTE_TORMENTA": {"nivel": "MEDIO", "medidas": "IDEAM", "protocolo": "Evacuar"}},
        "requisitos": ["POLIZA_ACCIDENTES"],
        "emergencias": {"SALUD": {"nombre": "Hospital de Guacarí", "telefono": "6022222222", "tiempo_traslado": 15}},
        "sostenibilidad": {"CERO_PLASTICOS": "", "APORTE_CONSERVACION": "5 % para siembra de árboles"},
        "tarifas_persona": [{"desde": 1, "hasta": 3, "valor": 60000}, {"desde": 4, "hasta": None, "valor": 50000}],
        "tarifa_neta": 40000,
        "comision_aliados": 10,
        "porcentaje_anticipo": 30,
        "dias_anticipacion": 2,
        "reprogramacion_clima": True,
        "alistamiento": ["FICHA_TECNICA"],
        "elaborado_por": "María Fernanda Ospina (prueba)",
    }
    respuesta = operador_api.post(f"{URL}/ficha-tecnica/", datos, format="json")
    assert respuesta.status_code == 201, respuesta.json()
    borrador.refresh_from_db()
    assert borrador.estaciones.count() == 3 and borrador.requisitos_legales.filter(esta_cumplido=True).count() == 1
    assert servicios.faltantes_para_publicar(borrador) == []
    leida = operador_api.get(f"{URL}/ficha-tecnica/", {"recorrido": borrador.id}).json()
    assert leida["emergencias"]["SALUD"]["tiempo_traslado"] == 15 and leida["ejes"]["OTRO"] == "Pesca artesanal"

    malo = {
        **datos,
        "estaciones": [{"numero_orden": 1, "tipo": "INTERMEDIA", "nombre": "X", "minuto_inicio": 0, "minuto_fin": 500}],
    }
    assert "estaciones" in operador_api.post(f"{URL}/ficha-tecnica/", malo, format="json").json()["errores"]
    assert "ejes" in operador_api.post(f"{URL}/ficha-tecnica/", {**datos, "ejes": {}}, format="json").json()["errores"]
