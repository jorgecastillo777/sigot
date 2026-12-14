import pytest

TIPOS = ["reservas", "ingresos", "paquetes-mas-vendidos", "clientes", "actividades", "capacitaciones"]


def test_dashboard_por_rol(admin_api, operador_api, cliente_api, api):
    datos = admin_api.get("/api/v1/reportes/dashboard/").data
    assert {"reservas_mes", "ingresos_mes", "tendencia_mensual", "top_paquetes", "operadores_pendientes"} <= set(datos)
    assert len(datos["tendencia_mensual"]) == 12
    assert "operadores_pendientes" not in operador_api.get("/api/v1/reportes/dashboard/").data
    assert cliente_api.get("/api/v1/reportes/dashboard/").status_code == 403
    assert api.get("/api/v1/reportes/dashboard/").status_code == 401


@pytest.mark.parametrize("tipo", TIPOS)
def test_reportes_json_pdf_y_excel(admin_api, tipo):
    respuesta = admin_api.get(f"/api/v1/reportes/{tipo}/?fecha_desde=2025-01-01")
    assert respuesta.status_code == 200 and respuesta.data["columnas"]
    assert respuesta.data["filas"], f"El reporte {tipo} no tiene datos de demostración"
    pdf = admin_api.get(f"/api/v1/reportes/{tipo}/?formato=pdf")
    assert pdf.status_code == 200 and pdf["Content-Type"] == "application/pdf" and pdf.content.startswith(b"%PDF")
    excel = admin_api.get(f"/api/v1/reportes/{tipo}/?formato=xlsx")
    assert excel.status_code == 200 and excel.content.startswith(b"PK")
    assert "attachment" in excel["Content-Disposition"]


def test_ingresos_suma_solo_reservas_pagadas(admin_api):
    from apps.reservas.models import Reserva

    datos = admin_api.get("/api/v1/reportes/ingresos/?fecha_desde=2020-01-01").data
    esperado = sum(r.total for r in Reserva.objects.filter(estado__in=[Reserva.PAGADA, Reserva.COMPLETADA]))
    assert datos["resumen"]["ingresos_totales"] == esperado
    por_paquete = admin_api.get("/api/v1/reportes/ingresos/?agrupar=paquete&fecha_desde=2020-01-01").data
    assert por_paquete["columnas"][0]["titulo"] == "Paquete"


def test_operador_solo_ve_datos_de_su_empresa(operador_api):
    filas = operador_api.get("/api/v1/reportes/paquetes-mas-vendidos/?fecha_desde=2020-01-01").data["filas"]
    assert filas and {f["operador"] for f in filas} == {"Pacífico Travel S.A.S."}
    assert operador_api.get("/api/v1/reportes/capacitaciones/").status_code == 403
    assert operador_api.get("/api/v1/reportes/inexistente/").status_code == 404


def test_historial_de_exportaciones(admin_api, operador_api):
    operador_api.get("/api/v1/reportes/reservas/?formato=xlsx")
    admin_api.get("/api/v1/reportes/ingresos/?formato=pdf")
    assert operador_api.get("/api/v1/reportes/historial/").data["count"] == 1
    assert admin_api.get("/api/v1/reportes/historial/").data["count"] == 2
