from rest_framework.routers import SimpleRouter

from .views import ActividadViewSet, HotelViewSet, TarifaHotelViewSet

router = SimpleRouter()
router.register("hoteles", HotelViewSet, basename="hotel")
router.register("tarifas-hotel", TarifaHotelViewSet, basename="tarifa-hotel")
router.register("actividades", ActividadViewSet, basename="actividad")
urlpatterns = router.urls
