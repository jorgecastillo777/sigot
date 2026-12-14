import re
import unicodedata

from rest_framework.filters import SearchFilter

VARIANTES = {"a": "[aáàä]", "e": "[eéèë]", "i": "[iíìï]", "o": "[oóòö]", "u": "[uúùü]", "n": "[nñ]"}


def sin_tildes(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def patron_sin_tildes(termino):
    """'cafe' o 'café' -> 'c[aáàä]f[eéèë]': busca sin importar tildes, en SQLite y PostgreSQL."""
    return "".join(VARIANTES.get(c, re.escape(c)) for c in sin_tildes(termino))


class BusquedaSinTildes(SearchFilter):
    """?search= que ignora mayúsculas y tildes (busca 'bogota' y encuentra 'Bogotá')."""

    def construct_search(self, field_name, queryset=None):
        return f"{field_name}__iregex"

    def get_search_terms(self, request):
        return [patron_sin_tildes(termino) for termino in super().get_search_terms(request)]
