from django.urls import path
from rest_framework.routers import SimpleRouter

from . import views

router = SimpleRouter()
router.register("usuarios", views.UsuarioViewSet, basename="usuario")
router.register("roles", views.RolViewSet, basename="rol")
router.register("operadores", views.OperadorViewSet, basename="operador")

urlpatterns = [
    path("auth/registro/", views.RegistroView.as_view(), name="registro"),
    path("auth/login/", views.LoginView.as_view(), name="login"),
    path("auth/refresh/", views.RefrescarTokenView.as_view(), name="token-refresh"),
    path("auth/logout/", views.LogoutView.as_view(), name="logout"),
    path("auth/perfil/", views.PerfilView.as_view(), name="perfil"),
    path("auth/cambiar-password/", views.CambiarPasswordView.as_view(), name="cambiar-password"),
    path("auth/recuperar-password/", views.SolicitarRecuperacionView.as_view(), name="recuperar-password"),
    path("auth/restablecer-password/", views.ConfirmarRecuperacionView.as_view(), name="restablecer-password"),
    path("clientes/", views.ClienteBusquedaView.as_view(), name="clientes"),
    *router.urls,
]
