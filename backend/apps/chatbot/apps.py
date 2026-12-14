from django.apps import AppConfig


class ChatbotConfig(AppConfig):
    """Módulo 11: chatbot de atención turística (preguntas frecuentes + consultas en vivo + WhatsApp)."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.chatbot"
    verbose_name = "Chatbot"
