from django.db.models import Count
from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.comun.permissions import PermisoPorRol, tiene_permiso

from .models import ConversacionChatbot, PreguntaFrecuente
from .motor import responder
from .serializers import ConversacionSerializer, MensajeSerializer, PreguntaFrecuenteSerializer


class MensajeChatbotView(APIView):
    """Envía un mensaje al chatbot y recibe la respuesta (texto, tarjetas, sugerencias y enlace de WhatsApp)."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "chatbot"
    serializer_class = MensajeSerializer

    def get(self, request):
        return Response(responder(""))

    def post(self, request):
        serializer = MensajeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        mensaje = serializer.validated_data["mensaje"]
        resultado = responder(mensaje)
        if mensaje.strip():
            ConversacionChatbot.objects.create(
                sesion=serializer.validated_data["sesion"],
                usuario=request.user if request.user.is_authenticated else None,
                mensaje=mensaje[:500],
                intencion=resultado["intencion"],
                respuesta=resultado["respuesta"],
            )
        return Response(resultado)


class PreguntaFrecuenteViewSet(viewsets.ModelViewSet):
    """Preguntas frecuentes del chatbot. Lectura pública; gestión del administrador."""

    serializer_class = PreguntaFrecuenteSerializer
    permission_classes = [PermisoPorRol]
    permiso_escritura = "chatbot.gestionar"
    search_fields = ["pregunta", "palabras_clave", "categoria"]
    filterset_fields = ["activa", "categoria"]

    def get_queryset(self):
        if tiene_permiso(self.request.user, "chatbot.gestionar"):
            return PreguntaFrecuente.objects.all()
        return PreguntaFrecuente.objects.filter(activa=True)


class ConversacionesView(generics.ListAPIView):
    """Mensajes recibidos por el chatbot y resumen por intención (administrador)."""

    serializer_class = ConversacionSerializer
    permission_classes = [PermisoPorRol]
    permiso_lectura = "chatbot.gestionar"
    search_fields = ["mensaje"]
    filterset_fields = ["intencion"]

    def get_queryset(self):
        return ConversacionChatbot.objects.all()

    def list(self, request, *args, **kwargs):
        respuesta = super().list(request, *args, **kwargs)
        respuesta.data["por_intencion"] = list(
            ConversacionChatbot.objects.values("intencion").annotate(total=Count("id")).order_by("-total")
        )
        return respuesta
