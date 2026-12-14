from rest_framework.routers import SimpleRouter

from .views import CapacitacionViewSet

router = SimpleRouter()
router.register("capacitaciones", CapacitacionViewSet, basename="capacitacion")
urlpatterns = router.urls
