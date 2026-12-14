from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import ConversacionesView, MensajeChatbotView, PreguntaFrecuenteViewSet

router = SimpleRouter()
router.register("chatbot/preguntas", PreguntaFrecuenteViewSet, basename="pregunta-frecuente")

urlpatterns = [
    path("chatbot/mensaje/", MensajeChatbotView.as_view(), name="chatbot-mensaje"),
    path("chatbot/conversaciones/", ConversacionesView.as_view(), name="chatbot-conversaciones"),
    *router.urls,
]
