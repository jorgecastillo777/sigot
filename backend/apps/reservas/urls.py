from rest_framework.routers import SimpleRouter

from .views import CotizacionViewSet, ReservaViewSet

router = SimpleRouter()
router.register("reservas", ReservaViewSet, basename="reserva")
router.register("cotizaciones", CotizacionViewSet, basename="cotizacion")
urlpatterns = router.urls
