import contextlib

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django_filters import rest_framework as filtros
from rest_framework import generics, mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.comun.emails import enviar_correo
from apps.comun.permissions import PermisoPorRol, es_admin

from .models import OperadorTuristico, Rol, Usuario
from .permisos import PERMISOS
from .serializers import (
    CambiarPasswordSerializer,
    ConfirmarRecuperacionSerializer,
    LoginSerializer,
    LogoutSerializer,
    OperadorSerializer,
    RegistroSerializer,
    RolSerializer,
    SolicitarRecuperacionSerializer,
    UsuarioAdminSerializer,
    UsuarioResumenSerializer,
    UsuarioSerializer,
)

PARSERS = [JSONParser, MultiPartParser, FormParser]


def tokens_para(usuario):
    refresh = LoginSerializer.get_token(usuario)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


class RegistroView(generics.CreateAPIView):
    """Registro público de clientes y operadores turísticos (los operadores quedan pendientes de aprobación)."""

    serializer_class = RegistroSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = serializer.save()
        mensaje = "Tu cuenta en SIGOT fue creada correctamente. Ya puedes explorar destinos y reservar tus viajes."
        if usuario.es_operador:
            mensaje = (
                "Recibimos el registro de tu empresa. Un administrador revisará los datos y aprobará tu cuenta "
                "para que puedas publicar paquetes turísticos."
            )
        enviar_correo(
            "Bienvenido a SIGOT",
            usuario.email,
            f"¡Hola, {usuario.first_name}!",
            mensaje,
            boton_texto="Ir a SIGOT",
            boton_url=settings.FRONTEND_URL,
        )
        datos = {
            "usuario": UsuarioSerializer(usuario, context=self.get_serializer_context()).data,
            **tokens_para(usuario),
        }
        return Response(datos, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    """Inicio de sesión: devuelve access, refresh y los datos del usuario (incluye rol y permisos)."""

    serializer_class = LoginSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"


class RefrescarTokenView(TokenRefreshView):
    """Renueva el token de acceso usando el token refresh."""


class LogoutView(APIView):
    """Cierra la sesión invalidando el token refresh."""

    permission_classes = [IsAuthenticated]
    serializer_class = LogoutSerializer

    def post(self, request):
        with contextlib.suppress(TokenError):
            RefreshToken(request.data.get("refresh", "")).blacklist()
        return Response({"detail": "Sesión cerrada correctamente."})


class PerfilView(generics.RetrieveUpdateAPIView):
    """Consulta y edición del perfil del usuario autenticado."""

    serializer_class = UsuarioSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = PARSERS

    def get_object(self):
        return self.request.user


class CambiarPasswordView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CambiarPasswordSerializer

    def post(self, request):
        serializer = CambiarPasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["password_nueva"])
        request.user.save(update_fields=["password"])
        return Response({"detail": "Contraseña actualizada. Inicie sesión nuevamente."})


class SolicitarRecuperacionView(APIView):
    """Envía al correo un enlace para restablecer la contraseña (válido por 1 hora)."""

    permission_classes = [AllowAny]
    serializer_class = SolicitarRecuperacionSerializer
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = SolicitarRecuperacionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = Usuario.objects.filter(email__iexact=serializer.validated_data["email"], is_active=True).first()
        if usuario:
            uid = urlsafe_base64_encode(force_bytes(usuario.pk))
            token = default_token_generator.make_token(usuario)
            enlace = f"{settings.FRONTEND_URL}/restablecer-password?uid={uid}&token={token}"
            enviar_correo(
                "Recupera tu contraseña",
                usuario.email,
                "Restablecer contraseña",
                f"Hola {usuario.first_name}, recibimos una solicitud para restablecer tu contraseña. "
                "El enlace es válido por 1 hora. Si no fuiste tú, ignora este mensaje.",
                boton_texto="Crear nueva contraseña",
                boton_url=enlace,
            )
        return Response({"detail": "Si el correo está registrado, recibirás un enlace para restablecer tu contraseña."})


class ConfirmarRecuperacionView(APIView):
    permission_classes = [AllowAny]
    serializer_class = ConfirmarRecuperacionSerializer
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = ConfirmarRecuperacionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = serializer.validated_data["usuario"]
        usuario.set_password(serializer.validated_data["password"])
        usuario.save(update_fields=["password"])
        return Response({"detail": "Tu contraseña fue restablecida. Ya puedes iniciar sesión."})


class UsuarioFilter(filtros.FilterSet):
    rol = filtros.CharFilter(field_name="rol__codigo")

    class Meta:
        model = Usuario
        fields = ["rol", "is_active"]


class UsuarioViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Administración de usuarios (solo administrador). Los usuarios no se borran: se desactivan."""

    queryset = Usuario.objects.select_related("rol", "operador")
    serializer_class = UsuarioAdminSerializer
    permission_classes = [PermisoPorRol]
    permiso_lectura = "usuarios.gestionar"
    permiso_escritura = "usuarios.gestionar"
    parser_classes = PARSERS
    filterset_class = UsuarioFilter
    search_fields = ["email", "first_name", "last_name", "numero_documento"]
    ordering_fields = ["date_joined", "email", "first_name", "last_name"]

    @action(detail=True, methods=["post"])
    def activar(self, request, pk=None):
        usuario = self.get_object()
        usuario.is_active = True
        usuario.save(update_fields=["is_active"])
        return Response(self.get_serializer(usuario).data)

    @action(detail=True, methods=["post"])
    def desactivar(self, request, pk=None):
        usuario = self.get_object()
        if usuario == request.user:
            return Response({"detail": "No puede desactivar su propia cuenta.", "errores": None}, status=400)
        usuario.is_active = False
        usuario.save(update_fields=["is_active"])
        return Response(self.get_serializer(usuario).data)


class RolViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    """Roles del sistema y sus permisos. El administrador puede ajustar los permisos de cada rol."""

    queryset = Rol.objects.all()
    serializer_class = RolSerializer
    permission_classes = [PermisoPorRol]
    permiso_lectura = "usuarios.gestionar"
    permiso_escritura = "usuarios.gestionar"
    pagination_class = None
    filter_backends = []

    @action(detail=False, methods=["get"], url_path="permisos-disponibles")
    def permisos_disponibles(self, request):
        return Response([{"codigo": codigo, "descripcion": texto} for codigo, texto in PERMISOS.items()])


class OperadorViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet
):
    """Operadores turísticos: el administrador los consulta y aprueba; cada operador edita su empresa."""

    queryset = OperadorTuristico.objects.select_related("usuario")
    serializer_class = OperadorSerializer
    permission_classes = [PermisoPorRol]
    permiso_lectura = "usuarios.gestionar"
    permiso_escritura = "usuarios.gestionar"
    parser_classes = PARSERS
    filterset_fields = ["aprobado", "ciudad"]
    search_fields = ["razon_social", "nit", "usuario__email", "ciudad"]
    ordering_fields = ["razon_social", "creado"]

    @action(detail=True, methods=["post"])
    def aprobar(self, request, pk=None):
        operador = self.get_object()
        operador.aprobado = True
        operador.fecha_aprobacion = timezone.now()
        operador.save(update_fields=["aprobado", "fecha_aprobacion"])
        enviar_correo(
            "Tu empresa fue aprobada",
            operador.usuario.email,
            "¡Cuenta aprobada!",
            f"La empresa {operador.razon_social} fue aprobada en SIGOT. Ya puedes publicar tus paquetes turísticos.",
            boton_texto="Ir a mi panel",
            boton_url=f"{settings.FRONTEND_URL}/panel",
        )
        return Response(self.get_serializer(operador).data)

    @action(detail=True, methods=["post"])
    def revocar(self, request, pk=None):
        operador = self.get_object()
        operador.aprobado = False
        operador.save(update_fields=["aprobado"])
        return Response(self.get_serializer(operador).data)

    @action(detail=False, methods=["get", "put", "patch"], url_path="mi-empresa", permission_classes=[IsAuthenticated])
    def mi_empresa(self, request):
        """El operador consulta o actualiza los datos de su propia empresa."""
        if not request.user.es_operador:
            raise PermissionDenied("Solo los operadores turísticos tienen datos de empresa.")
        operador = request.user.perfil_operador
        if request.method == "GET":
            if operador is None:
                return Response(
                    {"detail": "Aún no ha registrado los datos de su empresa.", "errores": None}, status=404
                )
            return Response(self.get_serializer(operador).data)
        serializer = self.get_serializer(operador, data=request.data, partial=request.method == "PATCH")
        serializer.is_valid(raise_exception=True)
        serializer.save(usuario=request.user)
        return Response(serializer.data)


class ClienteBusquedaView(generics.ListAPIView):
    """Búsqueda de clientes para que operadores y administradores registren reservas o cotizaciones."""

    serializer_class = UsuarioResumenSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["email", "first_name", "last_name", "numero_documento"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Usuario.objects.none()
        usuario = self.request.user
        if not (es_admin(usuario) or usuario.tiene_permiso("reservas.gestionar")):
            raise PermissionDenied()
        return Usuario.objects.filter(rol__codigo=Rol.CLIENTE, is_active=True).select_related("rol")
