from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import IniciarPagoView, PagoViewSet, VerificarPagoView, WebhookWompiView

router = SimpleRouter()
router.register("pagos", PagoViewSet, basename="pago")

urlpatterns = [
    path("pagos/iniciar/", IniciarPagoView.as_view(), name="pago-iniciar"),
    path("pagos/verificar/", VerificarPagoView.as_view(), name="pago-verificar"),
    path("pagos/webhook/wompi/", WebhookWompiView.as_view(), name="pago-webhook"),
    *router.urls,
]
