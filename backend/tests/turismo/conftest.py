"""Datos del módulo de turismo: los crea el script de Supabase (sección 13, datos de prueba)."""

import pytest

from apps.turismo.models import PrestadorTuristico, Recorrido


@pytest.fixture
def publicado(db):
    return Recorrido.objects.get(nombre_comercial="Amanecer en la Madrevieja (prueba)")


@pytest.fixture
def borrador(db):
    return Recorrido.objects.get(nombre_comercial="Sendero de los Guaduales (prueba)")


@pytest.fixture
def lider(db):
    return PrestadorTuristico.objects.get(numero_registro="RNT-PRUEBA-001")
