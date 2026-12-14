"""Reglas que usa el panel de turismo del frontend: permisos por rol, estado inicial y nombres legibles."""

import pytest

from apps.turismo.models import Diligenciamiento, EstadoDiligenciamiento, NivelRiesgo, Riesgo

pytestmark = pytest.mark.django_db


def test_permisos_de_turismo_por_rol(admin_api, operador_api, cliente_api):
    def permisos(api):
        return {p if isinstance(p, str) else p["codigo"] for p in api.get("/api/v1/auth/perfil/").json()["permisos"]}

    assert {"turismo.gestionar", "turismo.catalogos"} <= permisos(admin_api)
    assert "turismo.gestionar" in permisos(operador_api)
    assert "turismo.catalogos" not in permisos(operador_api)
    assert not {"turismo.gestionar", "turismo.catalogos"} & permisos(cliente_api)


def test_catalogos_solo_con_permiso(admin_api, operador_api):
    datos = {"codigo": "PRUEBA_PANEL", "nombre": "Prueba del panel"}
    assert operador_api.post("/api/v1/turismo/catalogos/temporadas/", datos).status_code == 403
    assert admin_api.post("/api/v1/turismo/catalogos/temporadas/", datos).status_code == 201


def test_recorrido_nace_en_borrador_aunque_envien_otro_estado(operador_api, lider):
    creado = operador_api.post(
        "/api/v1/turismo/recorridos/",
        {"nombre_comercial": "Ruta del panel", "modalidad": 1, "prestador_lider": lider.id, "estado": 3},
    )
    assert creado.status_code == 201, creado.json()
    assert creado.json()["estado_codigo"] == "BORRADOR"
    otro = operador_api.patch(f"/api/v1/turismo/recorridos/{creado.json()['id']}/", {"estado": 3})
    assert otro.json()["estado_codigo"] == "BORRADOR"  # solo cambia con la acción cambiar-estado


def test_relacion_y_partes_traen_nombres(operador_api, borrador):
    riesgo, nivel = Riesgo.objects.first(), NivelRiesgo.objects.first()
    url = f"/api/v1/turismo/recorridos/{borrador.id}/riesgos/"
    creado = operador_api.post(url, {"riesgo": riesgo.id, "nivel": nivel.id})
    assert creado.status_code == 201, creado.json()
    fila = creado.json()
    assert fila["id"] == riesgo.id and fila["nombre"] == str(riesgo) and fila["nivel_nombre"] == str(nivel)
    estaciones = operador_api.get("/api/v1/turismo/estaciones/", {"recorrido": borrador.id}).json()["results"]
    assert all("tipo_nombre" in e and "recorrido_nombre" in e for e in estaciones)


def test_diligenciamiento_no_se_valida_por_edicion(operador_api):
    diligencia = Diligenciamiento.objects.exclude(estado__codigo="VALIDADO").first()
    validado = EstadoDiligenciamiento.objects.get(codigo="VALIDADO")
    respuesta = operador_api.patch(f"/api/v1/turismo/diligenciamientos/{diligencia.id}/", {"estado": validado.id})
    assert respuesta.status_code == 400
    assert "estado" in respuesta.json()["errores"]
