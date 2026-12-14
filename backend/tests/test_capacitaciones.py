from apps.capacitaciones.models import Capacitacion


def titulos(respuesta):
    return {c["titulo"] for c in respuesta.data["results"]}


def test_cada_rol_ve_sus_capacitaciones(cliente_api, operador_api, api):
    del_cliente = titulos(cliente_api.get("/api/v1/capacitaciones/"))
    assert "Viaja seguro: consejos para turistas" in del_cliente
    assert "Marketing digital para operadores" not in del_cliente
    assert "Marketing digital para operadores" in titulos(operador_api.get("/api/v1/capacitaciones/"))
    assert api.get("/api/v1/capacitaciones/").status_code == 401


def test_inscripcion_y_cancelacion(cliente_api):
    capacitacion = Capacitacion.objects.get(titulo__startswith="Viaja seguro")
    ruta = f"/api/v1/capacitaciones/{capacitacion.id}"
    assert cliente_api.post(f"{ruta}/inscribirse/").status_code == 400  # ya inscrita en los datos demo
    assert cliente_api.post(f"{ruta}/cancelar-inscripcion/").status_code == 200
    respuesta = cliente_api.post(f"{ruta}/inscribirse/")
    assert respuesta.status_code == 201 and respuesta.data["inscrito"] is True
    solo_operadores = Capacitacion.objects.get(titulo__startswith="Marketing")
    assert cliente_api.post(f"/api/v1/capacitaciones/{solo_operadores.id}/inscribirse/").status_code in (400, 403, 404)
    assert any(
        c["capacitacion"]["titulo"].startswith("Viaja seguro")
        for c in cliente_api.get("/api/v1/capacitaciones/mis-capacitaciones/").data
    )


def test_admin_crea_capacitacion_con_validaciones(admin_api, cliente_api):
    datos = {
        "titulo": "Primeros auxilios",
        "descripcion": "Taller",
        "instructor": "Cruz Roja",
        "modalidad": "PRESENCIAL",
        "fecha": "2030-01-15",
        "hora_inicio": "10:00",
        "hora_fin": "09:00",
        "cupo": 20,
        "dirigida_a": "TODOS",
    }
    respuesta = admin_api.post("/api/v1/capacitaciones/", datos, format="json")
    assert respuesta.status_code == 400 and {"hora_fin", "lugar"} & set(respuesta.data["errores"])
    datos.update(hora_fin="12:00", lugar="Sede principal")
    assert admin_api.post("/api/v1/capacitaciones/", datos, format="json").status_code == 201
    assert cliente_api.post("/api/v1/capacitaciones/", datos, format="json").status_code == 403


def test_registro_de_asistencia(admin_api):
    pasada = Capacitacion.objects.get(titulo__startswith="Turismo sostenible")
    participantes = admin_api.get(f"/api/v1/capacitaciones/{pasada.id}/participantes/").data
    registros = [{"participante": p["id"], "asistio": True} for p in participantes]
    respuesta = admin_api.post(f"/api/v1/capacitaciones/{pasada.id}/asistencia/", registros, format="json")
    assert respuesta.status_code == 200 and all(p["asistio"] for p in respuesta.data)
    futura = Capacitacion.objects.get(titulo__startswith="Viaja seguro")
    assert admin_api.post(f"/api/v1/capacitaciones/{futura.id}/asistencia/", [], format="json").status_code == 400


def test_admin_agrega_participante_respetando_publico_y_duplicados(admin_api):
    from apps.usuarios.models import Usuario

    capacitacion = Capacitacion.objects.get(titulo__startswith="Viaja seguro")  # dirigida a clientes
    santiago = Usuario.objects.get(email="santiago@example.com")
    url = f"/api/v1/capacitaciones/{capacitacion.id}/participantes/"
    respuesta = admin_api.post(url, {"usuario": santiago.id}, format="json")
    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data["usuario_email"] == "santiago@example.com"
    assert admin_api.post(url, {"usuario": santiago.id}, format="json").status_code == 400  # ya inscrito
    operador = Usuario.objects.get(email="pacifico@example.com")
    assert capacitacion.dirigida_a == Capacitacion.CLIENTES
    assert admin_api.post(url, {"usuario": operador.id}, format="json").status_code == 400  # otro público
