"""Permisos por rol de SIGOT y visibilidad pública del módulo de turismo (equivalente a las políticas RLS)."""

import pytest

pytestmark = pytest.mark.django_db


def test_esquema_turismo_y_documentacion(api):
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("SELECT count(*) FROM pg_tables WHERE schemaname = 'turismo'")
        assert cursor.fetchone()[0] == 58
    assert api.get("/api/health/").json()["status"] == "ok"
    esquema = api.get("/api/schema/?format=json").json()
    assert "/api/v1/turismo/recorridos/{id}/cotizar/" in esquema["paths"]


def test_cliente_tiene_la_misma_vista_que_un_visitante(cliente_api, publicado):
    assert cliente_api.get("/api/v1/turismo/recorridos/").json()["count"] == 1
    assert cliente_api.get("/api/v1/turismo/personas/").status_code == 403
    assert cliente_api.post("/api/v1/turismo/momentos-destacados/", {"recorrido": publicado.id}).status_code == 403


def test_visitante_solo_ve_recorridos_publicados(api, operador_api, publicado, borrador):
    nombres = [r["nombre_comercial"] for r in api.get("/api/v1/turismo/recorridos/").json()["results"]]
    assert nombres == [publicado.nombre_comercial]
    assert api.get(f"/api/v1/turismo/recorridos/{borrador.id}/").status_code == 404
    assert operador_api.get("/api/v1/turismo/recorridos/").json()["count"] == 2
    assert api.get("/api/v1/turismo/portafolio/").json()["count"] == 1


def test_hijos_de_un_borrador_ocultos_al_visitante(api, borrador, publicado):
    assert api.get(f"/api/v1/turismo/tarifas/?recorrido={borrador.id}").json()["count"] == 0
    assert api.get(f"/api/v1/turismo/tarifas/?recorrido={publicado.id}").json()["count"] == 5
    assert api.get(f"/api/v1/turismo/recorridos/{borrador.id}/ejes-tematicos/").status_code == 404


@pytest.mark.parametrize(
    "ruta",
    [
        "/api/v1/turismo/personas/",
        "/api/v1/turismo/diligenciamientos/",
        "/api/v1/turismo/instrumentos/",
        "/api/v1/turismo/articulaciones-potenciales/",
        "/api/v1/turismo/resumen/",
    ],
)
def test_recursos_privados_solo_para_gestores(api, cliente_api, operador_api, ruta):
    assert api.get(ruta).status_code == 401
    assert cliente_api.get(ruta).status_code == 403
    assert operador_api.get(ruta).status_code == 200


def test_secciones_privadas_de_un_recorrido(api, operador_api, publicado):
    assert api.get(f"/api/v1/turismo/recorridos/{publicado.id}/riesgos/").status_code == 401
    assert len(operador_api.get(f"/api/v1/turismo/recorridos/{publicado.id}/riesgos/").json()) == 4


def test_visitante_no_ve_datos_del_representante(api, operador_api):
    assert "representante" not in api.get("/api/v1/turismo/prestadores/").json()["results"][0]
    assert "representante" in operador_api.get("/api/v1/turismo/prestadores/").json()["results"][0]


def test_visitante_no_puede_escribir(api):
    assert api.post("/api/v1/turismo/personas/", {"nombre_completo": "X"}).status_code == 401
    assert api.post("/api/v1/turismo/catalogos/temporadas/", {"codigo": "X", "nombre": "X"}).status_code == 401


def test_catalogos_solo_los_edita_un_administrador(operador_api, admin_api):
    datos = {"codigo": "VACACIONES", "nombre": "Vacaciones escolares"}
    assert operador_api.post("/api/v1/turismo/catalogos/temporadas/", datos).status_code == 403
    assert admin_api.post("/api/v1/turismo/catalogos/temporadas/", datos).status_code == 201


def test_los_24_catalogos_responden(api):
    from apps.turismo.models import CATALOGOS

    for ruta in CATALOGOS:
        respuesta = api.get(f"/api/v1/turismo/catalogos/{ruta}/")
        assert respuesta.status_code == 200 and len(respuesta.json()) > 0, ruta
