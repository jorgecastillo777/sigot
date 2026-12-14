"""Reglas del modelo (CHECK y triggers de la BD) y reglas de negocio (cotizar, publicar, validar)."""

import pytest

from apps.turismo.models import Corregimiento, Diligenciamiento, Municipio, Persona, PrestadorTuristico

pytestmark = pytest.mark.django_db


def test_check_de_la_bd_llega_como_error_de_campo(operador_api, publicado):
    respuesta = operador_api.post(
        "/api/v1/turismo/tarifas/",
        {"recorrido": publicado.id, "tipo": 1, "visitantes_desde": 5, "visitantes_hasta": 2, "valor_cop": "1000"},
    )
    assert respuesta.status_code == 400
    assert "visitantes_hasta" in respuesta.json()["errores"]


def test_maximo_tres_momentos_destacados(operador_api, publicado):
    respuesta = operador_api.post(
        "/api/v1/turismo/momentos-destacados/", {"recorrido": publicado.id, "numero_orden": 4, "descripcion": "Otro"}
    )
    assert respuesta.json()["errores"] == {"numero_orden": ["Debe estar entre 1 y 3 (máximo tres momentos)."]}


def test_trigger_aliado_no_puede_ser_el_lider(operador_api, publicado):
    respuesta = operador_api.post(
        f"/api/v1/turismo/recorridos/{publicado.id}/aliados/", {"prestador": publicado.prestador_lider_id}
    )
    assert respuesta.status_code == 400
    assert "ya es el líder" in respuesta.json()["detail"]


def test_ubicacion_del_prestador_coherente(operador_api, lider):
    otro = Municipio.objects.get(codigo_dane="76111")  # Guadalajara de Buga (territorio del Valle del Cauca)
    respuesta = operador_api.patch(f"/api/v1/turismo/prestadores/{lider.id}/", {"municipio": otro.id})
    assert respuesta.status_code == 400 and "corregimiento" in respuesta.json()["errores"]
    assert Corregimiento.objects.filter(municipio=lider.municipio).exists()


def test_cotizar_aplica_rango_y_anticipo(api, publicado):
    cotizacion = api.get(f"/api/v1/turismo/recorridos/{publicado.id}/cotizar/?visitantes=6").json()
    assert cotizacion["valor_por_persona"] == 80000  # rango 4 a 8
    assert cotizacion["total"] == 480000
    assert cotizacion["anticipo"] == 240000  # 50 % de anticipo


def test_cotizar_respeta_el_tamano_del_grupo(api, publicado):
    respuesta = api.get(f"/api/v1/turismo/recorridos/{publicado.id}/cotizar/?visitantes=40")
    assert respuesta.status_code == 400 and "máximo" in respuesta.json()["errores"]["visitantes"][0]
    assert api.get(f"/api/v1/turismo/recorridos/{publicado.id}/cotizar/?visitantes=abc").status_code == 400


def test_publicar_exige_ficha_completa(operador_api, borrador, publicado):
    respuesta = operador_api.post(f"/api/v1/turismo/recorridos/{borrador.id}/cambiar-estado/", {"estado": "PUBLICADO"})
    assert respuesta.status_code == 400 and "ubicación" in respuesta.json()["errores"]["estado"][0]
    ok = operador_api.post(f"/api/v1/turismo/recorridos/{publicado.id}/cambiar-estado/", {"estado": "INACTIVO"})
    assert ok.json()["estado_codigo"] == "INACTIVO"


def test_ficha_completa_y_avance(api, operador_api, publicado):
    publica = api.get(f"/api/v1/turismo/recorridos/{publicado.id}/ficha/").json()
    assert len(publica["estaciones"]) == 3 and publica["ubicacion"] is not None
    assert "riesgos" not in publica  # sección privada
    privada = operador_api.get(f"/api/v1/turismo/recorridos/{publicado.id}/ficha/").json()
    assert len(privada["riesgos"]) == 4
    avance = operador_api.get(f"/api/v1/turismo/recorridos/{publicado.id}/avance/").json()
    assert avance["items_cumplidos"] == 4 and avance["faltantes_para_publicar"] == []


def test_validar_diligenciamiento(operador_api):
    ficha = Diligenciamiento.objects.get(estado__codigo="DILIGENCIADO")
    otro = Persona.objects.get(numero_documento="1000000003")
    sin_declaracion = operador_api.post(
        f"/api/v1/turismo/diligenciamientos/{ficha.id}/validar/", {"persona_valida": otro.id}
    )
    assert sin_declaracion.status_code == 400
    operador_api.patch(
        f"/api/v1/turismo/diligenciamientos/{ficha.id}/",
        {
            "acepta_declaracion_veracidad": True,
            "persona_firmante": ficha.persona_elabora_id,
            "fecha_declaracion": "2026-12-01",
        },
    )
    validado = operador_api.post(f"/api/v1/turismo/diligenciamientos/{ficha.id}/validar/", {"persona_valida": otro.id})
    assert validado.status_code == 200 and validado.json()["estado_codigo"] == "VALIDADO"


def test_declaracion_sin_firmante_rechazada(operador_api):
    ficha = Diligenciamiento.objects.get(estado__codigo="DILIGENCIADO")
    respuesta = operador_api.patch(
        f"/api/v1/turismo/diligenciamientos/{ficha.id}/", {"acepta_declaracion_veracidad": True}
    )
    assert "acepta_declaracion_veracidad" in respuesta.json()["errores"]


def test_actualizado_en_lo_mantiene_el_trigger(operador_api, lider):
    antes = lider.actualizado_en
    operador_api.patch(f"/api/v1/turismo/prestadores/{lider.id}/", {"colores_marca": "Verde"})
    assert PrestadorTuristico.objects.get(pk=lider.pk).actualizado_en > antes
