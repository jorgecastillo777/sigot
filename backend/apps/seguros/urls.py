from rest_framework.routers import SimpleRouter

from .views import SeguroViewSet

router = SimpleRouter()
router.register("seguros", SeguroViewSet, basename="seguro")
urlpatterns = router.urls
