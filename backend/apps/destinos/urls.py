from rest_framework.routers import SimpleRouter

from .views import CategoriaViewSet, DestinoViewSet

router = SimpleRouter()
router.register("categorias", CategoriaViewSet, basename="categoria")
router.register("destinos", DestinoViewSet, basename="destino")
urlpatterns = router.urls
