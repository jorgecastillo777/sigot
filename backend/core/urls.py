"""Rutas principales de SIGOT. Todas las rutas de la API cuelgan de /api/v1/."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

from apps.comun.views import inicio

admin.site.site_header = "SIGOT - Administración"
admin.site.site_title = "SIGOT"
admin.site.index_title = "Sistema Integral de Gestión para Operadores Turísticos"

urlpatterns = [
    path("", inicio, name="inicio"),
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/v1/", include("apps.usuarios.urls")),
    path("api/v1/", include("apps.destinos.urls")),
    path("api/v1/", include("apps.servicios.urls")),
    path("api/v1/", include("apps.paquetes.urls")),
    path("api/v1/", include("apps.ofertas.urls")),
    path("api/v1/", include("apps.itinerarios.urls")),
    path("api/v1/", include("apps.seguros.urls")),
    path("api/v1/", include("apps.reservas.urls")),
    path("api/v1/", include("apps.pagos.urls")),
    path("api/v1/", include("apps.capacitaciones.urls")),
    path("api/v1/", include("apps.reportes.urls")),
    path("api/v1/", include("apps.chatbot.urls")),
    path("api/v1/turismo/", include("apps.turismo.api.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "apps.comun.views.no_encontrado"
handler500 = "apps.comun.views.error_servidor"
