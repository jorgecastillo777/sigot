from rest_framework.routers import SimpleRouter

from .views import PaqueteViewSet, SalidaViewSet

router = SimpleRouter()
router.register("paquetes", PaqueteViewSet, basename="paquete")
router.register("salidas", SalidaViewSet, basename="salida")
urlpatterns = router.urls
