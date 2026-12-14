import re

from django.core import mail

from apps.usuarios.models import Usuario

from .conftest import autenticar

REGISTRO = {
    "email": "nueva.clienta@example.com",
    "first_name": "Nueva",
    "last_name": "Clienta",
    "tipo_documento": "CC",
    "numero_documento": "55555555",
    "telefono": "3001112233",
    "password": "ClaveSegura2026*",
    "password_confirmacion": "ClaveSegura2026*",
    "acepta_tratamiento_datos": True,
}


def test_salud(api):
    respuesta = api.get("/api/health/")
    assert respuesta.status_code == 200
    assert respuesta.json()["database"] == "ok"


def test_registro_cliente_envia_correo_y_devuelve_tokens(api):
    respuesta = api.post("/api/v1/auth/registro/", REGISTRO, format="json")
    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data["usuario"]["rol"] == "CLIENTE"
    assert respuesta.data["access"] and respuesta.data["refresh"]
    assert len(mail.outbox) == 1 and "nueva.clienta@example.com" in mail.outbox[0].to


def test_registro_valida_contrasenas_y_documento(api):
    datos = {**REGISTRO, "password_confirmacion": "Otra2026*xx", "numero_documento": "1"}
    respuesta = api.post("/api/v1/auth/registro/", datos, format="json")
    assert respuesta.status_code == 400
    assert respuesta.data["detail"]
    assert {"password_confirmacion", "numero_documento"} <= set(respuesta.data["errores"])


def test_registro_operador_requiere_empresa_y_queda_pendiente(api):
    datos = {**REGISTRO, "email": "agencia@example.com", "numero_documento": "66666666", "tipo_cuenta": "OPERADOR"}
    assert api.post("/api/v1/auth/registro/", datos, format="json").status_code == 400
    datos["empresa"] = {"razon_social": "Agencia Prueba", "nit": "900999888-1", "ciudad": "Cali"}
    respuesta = api.post("/api/v1/auth/registro/", datos, format="json")
    assert respuesta.status_code == 201, respuesta.data
    usuario = Usuario.objects.get(email="agencia@example.com")
    assert usuario.codigo_rol == "OPERADOR" and usuario.operador.aprobado is False


def test_login_incorrecto_y_perfil_protegido(api):
    respuesta = api.post("/api/v1/auth/login/", {"email": "laura@example.com", "password": "mala"}, format="json")
    assert respuesta.status_code == 401
    assert api.get("/api/v1/auth/perfil/").status_code == 401
    autenticar(api, "LAURA@example.com")
    perfil = api.get("/api/v1/auth/perfil/")
    assert perfil.status_code == 200 and perfil.data["email"] == "laura@example.com"
    assert "reservas.crear" in perfil.data["permisos"]


def test_recuperacion_de_contrasena_por_correo(api):
    respuesta = api.post("/api/v1/auth/recuperar-password/", {"email": "camila@example.com"}, format="json")
    assert respuesta.status_code == 200
    enlace = re.search(r"uid=([\w-]+)&token=([\w-]+)", mail.outbox[-1].body)
    uid, token = enlace.groups()
    datos = {"uid": uid, "token": token, "password": "NuevaClave2026*", "password_confirmacion": "NuevaClave2026*"}
    assert api.post("/api/v1/auth/restablecer-password/", datos, format="json").status_code == 200
    autenticar(api, "camila@example.com", "NuevaClave2026*")
    # El mismo enlace no se puede volver a usar
    assert api.post("/api/v1/auth/restablecer-password/", datos, format="json").status_code == 400


def test_correo_inexistente_responde_igual(api):
    respuesta = api.post("/api/v1/auth/recuperar-password/", {"email": "nadie@example.com"}, format="json")
    assert respuesta.status_code == 200 and len(mail.outbox) == 0


def test_control_de_acceso_por_rol(cliente_api, operador_api, admin_api):
    assert cliente_api.get("/api/v1/usuarios/").status_code == 403
    assert operador_api.get("/api/v1/usuarios/").status_code == 403
    assert admin_api.get("/api/v1/usuarios/").status_code == 200
    assert admin_api.get("/api/v1/roles/").status_code == 200


def test_admin_aprueba_operador_pendiente(admin_api):
    operador = Usuario.objects.get(email="nuevo.operador@example.com").operador
    respuesta = admin_api.post(f"/api/v1/operadores/{operador.id}/aprobar/")
    assert respuesta.status_code == 200
    operador.refresh_from_db()
    assert operador.aprobado
