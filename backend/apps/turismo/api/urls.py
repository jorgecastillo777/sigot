"""Rutas del módulo de turismo, montadas en /api/v1/turismo/ (documentación en /api/docs/)."""

from django.urls import path
from rest_framework.routers import DefaultRouter

from . import catalogos, formularios, generales, instrumentos, prestadores, recorridos

router = DefaultRouter()
for ruta, vista in catalogos.CATALOGO_VIEWSETS.items():
    router.register(f"catalogos/{ruta}", vista, basename=f"turismo-cat-{ruta}")
RECURSOS = {
    "departamentos": catalogos.DepartamentoViewSet,
    "municipios": catalogos.MunicipioViewSet,
    "corregimientos": catalogos.CorregimientoViewSet,
    "veredas": catalogos.VeredaViewSet,
    "entidades-emergencia": catalogos.EntidadEmergenciaViewSet,
    "personas": prestadores.PersonaViewSet,
    "prestadores": prestadores.PrestadorViewSet,
    "canales-contacto": prestadores.CanalContactoViewSet,
    "recorridos": recorridos.RecorridoViewSet,
    "portafolio": recorridos.PortafolioViewSet,
    **recorridos.RECORRIDO_PARTES,
    "instrumentos": instrumentos.InstrumentoViewSet,
    "diligenciamientos": instrumentos.DiligenciamientoViewSet,
}
for ruta, vista in RECURSOS.items():  # nombres con prefijo para no chocar con las rutas de SIGOT
    router.register(ruta, vista, basename=f"turismo-{ruta}")

LISTA = {"get": "list", "post": "create"}
DETALLE = {"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"}


def anidadas(padres, relaciones, fichas=None):
    """Rutas <padres>/<id>/<ruta>/ (lista) y <padres>/<id>/<ruta>/<id_elemento>/ (detalle)."""
    rutas = []
    for ruta, vista in relaciones.items():
        nombre = f"turismo-{padres}-{ruta}"
        rutas += [
            path(f"{padres}/<int:padre_id>/{ruta}/", vista.as_view(LISTA), name=nombre),
            path(
                f"{padres}/<int:padre_id>/{ruta}/<int:elemento_id>/", vista.as_view(DETALLE), name=f"{nombre}-detalle"
            ),
        ]
    for ruta, vista in (fichas or {}).items():
        rutas.append(path(f"{padres}/<int:padre_id>/{ruta}/", vista.as_view(DETALLE), name=f"turismo-{padres}-{ruta}"))
    return rutas


urlpatterns = [
    path("resumen/", generales.resumen, name="turismo-resumen"),
    path("formularios/opciones/", formularios.opciones, name="turismo-formularios-opciones"),
    path("formularios/portafolio/", formularios.portafolio, name="turismo-formulario-portafolio"),
    path("formularios/ficha-tecnica/", formularios.ficha_tecnica, name="turismo-formulario-ficha"),
    *anidadas("recorridos", recorridos.RECORRIDO_RELACIONES, recorridos.RECORRIDO_FICHAS),
    *anidadas("prestadores", prestadores.PRESTADOR_RELACIONES),
    *router.urls,
]
