from apps.paquetes.models import Paquete, SalidaPaquete
from apps.reservas.models import Reserva
from apps.seguros.models import Seguro


def viajeros(cantidad, inicio=70000000):
    return [
        {
            "nombres": f"Viajero {i}",
            "apellidos": "Prueba",
            "tipo_documento": "CC",
            "numero_documento": str(inicio + i),
            "es_titular": i == 0,
        }
        for i in range(cantidad)
    ]


def salida_futura(nombre="Ruta del Café y sabores de Ginebra"):
    return (
        SalidaPaquete.objects.filter(paquete__nombre=nombre, fecha_salida__gt="2000-01-01")
        .order_by("-fecha_salida")
        .first()
    )


def test_calculo_automatico_de_precio(api):
    paquete = Paquete.objects.get(nombre="Ruta del Café y sabores de Ginebra")
    seguro = Seguro.objects.get(nombre="Asistencia Básica")
    datos = {"paquete": paquete.id, "num_personas": 2, "seguros_por_viajero": [[seguro.id], []]}
    respuesta = api.post("/api/v1/reservas/calcular/", datos, format="json")
    assert respuesta.status_code == 200, respuesta.data
    valores = respuesta.data
    assert valores["subtotal"] == 1380000
    assert valores["descuento"] == 200000  # oferta de $100.000 por persona
    assert valores["total_seguros"] == 36000  # 12.000 x 3 días x 1 viajero
    assert valores["total"] == 1216000
    assert valores["tipo_sugerido"] == "INDIVIDUAL"
    assert (
        api.post("/api/v1/reservas/calcular/", {"paquete": paquete.id, "num_personas": 6}, format="json").data[
            "tipo_sugerido"
        ]
        == "GRUPAL"
    )


def test_cliente_reserva_y_descuenta_cupos(cliente_api, django_capture_on_commit_callbacks, mailoutbox):
    salida = salida_futura()
    cupos = salida.cupos_disponibles
    datos = {"salida": salida.id, "num_personas": 2, "viajeros": viajeros(2)}
    with django_capture_on_commit_callbacks(execute=True):
        respuesta = cliente_api.post("/api/v1/reservas/", datos, format="json")
    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data["estado"] == "PENDIENTE" and respuesta.data["total"] == 1180000
    assert "CANCELADA" in respuesta.data["acciones"]
    salida.refresh_from_db()
    assert salida.cupos_disponibles == cupos - 2
    assert len(mailoutbox) == 1
    assert f"/panel/reservas/{respuesta.data['id']}" in mailoutbox[0].body  # enlace a una ruta real del frontend


def test_reserva_grupal_desde_6_personas(cliente_api):
    salida = salida_futura()
    datos = {"salida": salida.id, "num_personas": 6, "viajeros": viajeros(6)}
    respuesta = cliente_api.post("/api/v1/reservas/", datos, format="json")
    assert respuesta.status_code == 400  # debe ser GRUPAL
    datos.update(tipo="GRUPAL", nombre_grupo="Familia Prueba")
    respuesta = cliente_api.post("/api/v1/reservas/", datos, format="json")
    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data["tipo"] == "GRUPAL"


def test_validaciones_de_reserva(cliente_api):
    salida = salida_futura()
    respuesta = cliente_api.post(
        "/api/v1/reservas/", {"salida": salida.id, "num_personas": 3, "viajeros": viajeros(2)}, format="json"
    )
    assert respuesta.status_code == 400
    repetidos = viajeros(2)
    repetidos[1]["numero_documento"] = repetidos[0]["numero_documento"]
    respuesta = cliente_api.post(
        "/api/v1/reservas/", {"salida": salida.id, "num_personas": 2, "viajeros": repetidos}, format="json"
    )
    assert respuesta.status_code == 400
    salida.cupos_disponibles = 1
    salida.save()
    respuesta = cliente_api.post(
        "/api/v1/reservas/", {"salida": salida.id, "num_personas": 2, "viajeros": viajeros(2)}, format="json"
    )
    assert respuesta.status_code == 400 and "cupo" in respuesta.data["detail"].lower()


def test_cancelar_devuelve_cupos_y_queda_en_historial(cliente_api):
    salida = salida_futura()
    reserva = cliente_api.post(
        "/api/v1/reservas/", {"salida": salida.id, "num_personas": 2, "viajeros": viajeros(2)}, format="json"
    ).data
    salida.refresh_from_db()
    cupos = salida.cupos_disponibles
    respuesta = cliente_api.post(
        f"/api/v1/reservas/{reserva['id']}/cambiar-estado/", {"estado": "CANCELADA"}, format="json"
    )
    assert respuesta.status_code == 200 and respuesta.data["estado"] == "CANCELADA"
    salida.refresh_from_db()
    assert salida.cupos_disponibles == cupos + 2
    assert [h["estado_nuevo"] for h in respuesta.data["historial"]][-1] == "CANCELADA"
    assert respuesta.data["acciones"] == []


def test_privacidad_y_permisos_entre_roles(cliente_api, otro_cliente_api, operador_api, otro_operador_api):
    salida = salida_futura()  # paquete de Cordillera Aventura
    reserva = cliente_api.post(
        "/api/v1/reservas/", {"salida": salida.id, "num_personas": 1, "viajeros": viajeros(1)}, format="json"
    ).data
    assert otro_cliente_api.get(f"/api/v1/reservas/{reserva['id']}/").status_code == 404
    assert operador_api.get(f"/api/v1/reservas/{reserva['id']}/").status_code == 404
    # El cliente no puede confirmarse su propia reserva
    assert (
        cliente_api.post(
            f"/api/v1/reservas/{reserva['id']}/cambiar-estado/", {"estado": "CONFIRMADA"}, format="json"
        ).status_code
        == 403
    )
    # El operador dueño del paquete sí, y no puede saltar a COMPLETADA
    ruta = f"/api/v1/reservas/{reserva['id']}/cambiar-estado/"
    assert otro_operador_api.post(ruta, {"estado": "CONFIRMADA"}, format="json").status_code == 200
    assert otro_operador_api.post(ruta, {"estado": "COMPLETADA"}, format="json").status_code == 400
    respuesta = otro_operador_api.post(ruta, {"estado": "PAGADA", "comentario": "Pago en efectivo"}, format="json")
    assert respuesta.status_code == 200 and respuesta.data["pagos"][0]["proveedor"] == "MANUAL"


def test_operador_registra_reserva_para_cliente_y_comprobante_pdf(otro_operador_api, cliente_api):
    from apps.usuarios.models import Usuario

    cliente = Usuario.objects.get(email="valentina@example.com")
    salida = salida_futura()
    datos = {"salida": salida.id, "num_personas": 1, "viajeros": viajeros(1, 80000000)}
    assert otro_operador_api.post("/api/v1/reservas/", datos, format="json").status_code == 400  # falta el cliente
    respuesta = otro_operador_api.post("/api/v1/reservas/", {**datos, "cliente": cliente.id}, format="json")
    assert respuesta.status_code == 201, respuesta.data
    pdf = otro_operador_api.get(f"/api/v1/reservas/{respuesta.data['id']}/comprobante/")
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")


def test_listados_por_rol(cliente_api, operador_api, admin_api):
    propias = cliente_api.get("/api/v1/reservas/?page_size=100").data["results"]
    assert propias and {r["cliente_nombre"] for r in propias} == {"Laura Gómez"}
    del_operador = operador_api.get("/api/v1/reservas/?page_size=100").data["results"]
    paquetes_pacifico = set(
        Paquete.objects.filter(operador__razon_social__startswith="Pacífico").values_list("id", flat=True)
    )
    assert del_operador and all(r["paquete_id"] in paquetes_pacifico for r in del_operador)
    assert admin_api.get("/api/v1/reservas/").data["count"] == Reserva.objects.count()


def test_cotizacion_pdf_y_conversion(operador_api):
    paquete = Paquete.objects.get(nombre="Cali Salsa y Sabor")
    datos = {
        "paquete": paquete.id,
        "nombre_cliente": "Laura Gómez",
        "email_cliente": "laura@example.com",
        "num_personas": 2,
    }
    respuesta = operador_api.post("/api/v1/cotizaciones/", datos, format="json")
    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data["total"] == 2 * 1096500
    cotizacion = respuesta.data["id"]
    assert operador_api.get(f"/api/v1/cotizaciones/{cotizacion}/pdf/").content.startswith(b"%PDF")
    salida = SalidaPaquete.objects.filter(paquete=paquete).order_by("-fecha_salida").first()
    convertir = {"salida": salida.id, "viajeros": viajeros(2, 90000000)}
    respuesta = operador_api.post(f"/api/v1/cotizaciones/{cotizacion}/convertir/", convertir, format="json")
    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data["estado"] == "CONVERTIDA" and respuesta.data["reserva_codigo"]


def test_cotizacion_vigencia_vacia_usa_valor_por_defecto(operador_api):
    """El formulario envía null cuando no se elige fecha: se aplican 15 días al crear y no se cambia al editar."""
    from datetime import timedelta

    from django.utils import timezone

    paquete = Paquete.objects.get(nombre="Cali Salsa y Sabor")
    datos = {
        "paquete": paquete.id,
        "nombre_cliente": "Colegio",
        "email_cliente": "colegio@example.com",
        "num_personas": 3,
        "vigencia_hasta": None,
    }
    respuesta = operador_api.post("/api/v1/cotizaciones/", datos, format="json")
    assert respuesta.status_code == 201, respuesta.data
    esperado = (timezone.localdate() + timedelta(days=15)).isoformat()
    assert respuesta.data["vigencia_hasta"] == esperado
    edicion = operador_api.patch(
        f"/api/v1/cotizaciones/{respuesta.data['id']}/", {"vigencia_hasta": None, "num_personas": 4}, format="json"
    )
    assert edicion.status_code == 200, edicion.data
    assert edicion.data["vigencia_hasta"] == esperado and edicion.data["num_personas"] == 4


def test_busqueda_de_clientes_para_operador(operador_api, cliente_api):
    respuesta = operador_api.get("/api/v1/clientes/", {"search": "laura"})
    assert respuesta.status_code == 200
    laura = next(c for c in respuesta.data["results"] if c["email"] == "laura@example.com")
    assert laura["first_name"] == "Laura" and laura["numero_documento"] and laura["rol"] == "CLIENTE"
    assert cliente_api.get("/api/v1/clientes/", {"search": "laura"}).status_code == 403


def test_cotizacion_rechazada_no_se_convierte(operador_api):
    paquete = Paquete.objects.get(nombre="Cali Salsa y Sabor")
    datos = {
        "paquete": paquete.id,
        "nombre_cliente": "Laura Gómez",
        "email_cliente": "laura@example.com",
        "num_personas": 1,
    }
    cotizacion = operador_api.post("/api/v1/cotizaciones/", datos, format="json").data["id"]
    assert operador_api.post(f"/api/v1/cotizaciones/{cotizacion}/enviar/").status_code == 200
    estado = operador_api.post(
        f"/api/v1/cotizaciones/{cotizacion}/cambiar-estado/", {"estado": "RECHAZADA"}, format="json"
    )
    assert estado.status_code == 200, estado.data
    salida = SalidaPaquete.objects.filter(paquete=paquete).order_by("-fecha_salida").first()
    respuesta = operador_api.post(
        f"/api/v1/cotizaciones/{cotizacion}/convertir/",
        {"salida": salida.id, "viajeros": viajeros(1, 91000000)},
        format="json",
    )
    assert respuesta.status_code == 400 and "rechazada" in str(respuesta.data).lower()
