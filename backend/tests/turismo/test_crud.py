"""CRUD de las entidades, fichas 1:1 y relaciones de llave compuesta."""

import pytest

from apps.turismo.models import BancoFotografico, Municipio, NivelDificultad, Persona, RecorridoUbicacion, TipoFoto

pytestmark = pytest.mark.django_db


def test_crud_persona(operador_api):
    creada = operador_api.post(
        "/api/v1/turismo/personas/", {"nombre_completo": "Pedro Pérez", "numero_documento": "555"}
    )
    assert creada.status_code == 201
    pk = creada.json()["id"]
    assert creada.json()["creado_en"]  # lo pone la base de datos
    assert (
        operador_api.patch(f"/api/v1/turismo/personas/{pk}/", {"nombre_completo": "Pedro P."}).json()["nombre_completo"]
        == "Pedro P."
    )
    assert operador_api.delete(f"/api/v1/turismo/personas/{pk}/").status_code == 204
    assert not Persona.objects.filter(pk=pk).exists()


def test_crear_prestador_y_recorrido(operador_api):
    persona = Persona.objects.create(nombre_completo="Rosa Gómez")
    municipio = Municipio.objects.get(codigo_dane="76318")
    prestador = operador_api.post(
        "/api/v1/turismo/prestadores/",
        {"nombre_comercial": "Garzas del Valle", "representante": persona.id, "municipio": municipio.id},
    )
    assert prestador.status_code == 201, prestador.json()
    recorrido = operador_api.post(
        "/api/v1/turismo/recorridos/",
        {
            "nombre_comercial": "Ruta de las Garzas",
            "modalidad": 1,
            "estado": 1,
            "prestador_lider": prestador.json()["id"],
        },
    )
    assert recorrido.status_code == 201, recorrido.json()
    assert recorrido.json()["estado_codigo"] == "BORRADOR"


def test_ficha_1a1_put_crea_y_luego_reemplaza(operador_api, borrador):
    url = f"/api/v1/turismo/recorridos/{borrador.id}/ubicacion/"
    assert operador_api.get(url).status_code == 404
    creada = operador_api.put(url, {"punto_encuentro": "Parque", "latitud_inicio": "3.76"})
    assert creada.status_code == 201
    assert creada.json()["ecosistema_sector"] == "Madrevieja Videles"  # valor por defecto del modelo
    assert operador_api.patch(url, {"punto_encuentro": "Muelle"}).json()["punto_encuentro"] == "Muelle"
    assert operador_api.delete(url).status_code == 204
    assert not RecorridoUbicacion.objects.filter(recorrido=borrador).exists()


def test_relacion_de_llave_compuesta(operador_api, borrador):
    url = f"/api/v1/turismo/recorridos/{borrador.id}/ejes-tematicos/"
    creada = operador_api.post(url, {"eje_tematico": 1, "detalle": "Aves"})
    assert creada.status_code == 201, creada.json()
    assert operador_api.post(url, {"eje_tematico": 1}).status_code == 400  # ya está asociado
    detalle = f"{url}1/"
    editada = operador_api.patch(detalle, {"detalle": "Aves acuáticas", "eje_tematico": 2})
    assert editada.json()["detalle"] == "Aves acuáticas" and editada.json()["eje_tematico"] == 1
    assert len(operador_api.get(url).json()) == 1
    assert operador_api.delete(detalle).status_code == 204
    assert operador_api.get(detalle).status_code == 404


def test_relaciones_del_prestador(operador_api, lider):
    assert len(operador_api.get(f"/api/v1/turismo/prestadores/{lider.id}/respaldos/").json()) == 3
    usados = BancoFotografico.objects.filter(prestador=lider).values("tipo_foto")
    nuevo = TipoFoto.objects.exclude(id__in=usados).first()
    fotos = operador_api.post(
        f"/api/v1/turismo/prestadores/{lider.id}/banco-fotografico/", {"tipo_foto": nuevo.id, "cantidad_fotos": 3}
    )
    assert fotos.status_code == 201
    negativo = operador_api.patch(
        f"/api/v1/turismo/prestadores/{lider.id}/banco-fotografico/{nuevo.id}/", {"cantidad_fotos": -1}
    )
    assert negativo.status_code == 400


def test_borrar_registro_en_uso_responde_409(admin_api):
    en_uso = NivelDificultad.objects.get(codigo="MODERADO")  # lo usa el recorrido publicado
    assert admin_api.delete(f"/api/v1/turismo/catalogos/niveles-dificultad/{en_uso.id}/").status_code == 409


def test_filtros_y_busqueda(api, operador_api):
    assert api.get("/api/v1/turismo/portafolio/?search=Amanecer").json()["count"] == 1
    assert operador_api.get("/api/v1/turismo/recorridos/?estado__codigo=BORRADOR").json()["count"] == 1
    guacari = Municipio.objects.get(codigo_dane="76318")
    municipios = api.get(f"/api/v1/turismo/municipios/?departamento={guacari.departamento_id}&page_size=100").json()
    nombres = (
        [m["nombre"] for m in municipios.get("results", municipios)]
        if isinstance(municipios, dict)
        else [m["nombre"] for m in municipios]
    )
    assert len(nombres) == 42 and "Guacarí" in nombres and nombres[0] == "Alcalá"  # los 42 del Valle, por nombre
