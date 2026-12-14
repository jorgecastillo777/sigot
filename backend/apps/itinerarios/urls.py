from django.urls import path

from .views import ItinerarioPaqueteView

urlpatterns = [
    path("paquetes/<int:paquete_id>/itinerario/", ItinerarioPaqueteView.as_view(), name="itinerario-paquete"),
]
