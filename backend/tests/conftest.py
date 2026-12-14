import io
import os

import pytest
from django.core.cache import cache
from django.core.management import call_command
from rest_framework.test import APIClient

PASSWORD = "Prueba-SIGOT-2026"
os.environ["DEMO_PASSWORD"] = PASSWORD


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    """Carga una sola vez el esquema de turismo (script de Supabase) y los datos de demostración."""
    with django_db_blocker.unblock():
        call_command("cargar_esquema", stdout=io.StringIO())
        call_command("seed_demo", stdout=io.StringIO())


@pytest.fixture(autouse=True)
def limpiar_cache():
    cache.clear()
    yield
    cache.clear()


def autenticar(cliente, email, password=PASSWORD):
    respuesta = cliente.post("/api/v1/auth/login/", {"email": email, "password": password}, format="json")
    assert respuesta.status_code == 200, respuesta.data
    cliente.credentials(HTTP_AUTHORIZATION=f"Bearer {respuesta.data['access']}")
    return cliente


@pytest.fixture
def api(db):
    return APIClient()


@pytest.fixture
def admin_api(db):
    return autenticar(APIClient(), "admin@example.com")


@pytest.fixture
def operador_api(db):
    return autenticar(APIClient(), "pacifico@example.com")


@pytest.fixture
def otro_operador_api(db):
    return autenticar(APIClient(), "cordillera@example.com")


@pytest.fixture
def cliente_api(db):
    return autenticar(APIClient(), "laura@example.com")


@pytest.fixture
def otro_cliente_api(db):
    return autenticar(APIClient(), "andres@example.com")
