from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.comun.permissions import es_admin, operador_de, tiene_permiso
from apps.paquetes.models import Paquete

from .models import Itinerario
from .serializers import ItinerarioSerializer


class ItinerarioPaqueteView(generics.GenericAPIView):
    """
    GET  /paquetes/{id}/itinerario/  consulta el itinerario (público si el paquete está publicado).
    PUT  /paquetes/{id}/itinerario/  reemplaza el itinerario completo (operador dueño o administrador).
    """

    serializer_class = ItinerarioSerializer
    permission_classes = [AllowAny]

    def obtener_paquete(self, paquete_id, escritura=False):
        paquete = get_object_or_404(Paquete.objects.select_related("operador"), pk=paquete_id)
        usuario = self.request.user
        es_dueno = es_admin(usuario) or (operador_de(usuario) is not None and paquete.operador == operador_de(usuario))
        if escritura:
            if not tiene_permiso(usuario, "itinerarios.gestionar") or not es_dueno:
                raise PermissionDenied(
                    "Solo el operador dueño del paquete o el administrador pueden modificar el itinerario."
                )
        elif not (paquete.esta_publicado or es_dueno):
            raise NotFound("Paquete no encontrado.")
        return paquete

    def get(self, request, paquete_id):
        paquete = self.obtener_paquete(paquete_id)
        itinerario = (
            Itinerario.objects.filter(paquete=paquete)
            .prefetch_related("dias__hotel", "dias__items__actividad", "dias__items__destino")
            .first()
        )
        if itinerario is None:
            return Response(
                {"id": None, "paquete": paquete.id, "descripcion_general": "", "dias": [], "actualizado": None}
            )
        return Response(self.get_serializer(itinerario).data)

    def put(self, request, paquete_id):
        paquete = self.obtener_paquete(paquete_id, escritura=True)
        serializer = self.get_serializer(data=request.data, context={"request": request, "paquete": paquete})
        serializer.is_valid(raise_exception=True)
        itinerario = serializer.guardar()
        return Response(self.get_serializer(itinerario).data)

    def get_serializer_context(self):
        contexto = super().get_serializer_context()
        if "paquete_id" in self.kwargs:
            contexto["paquete"] = get_object_or_404(Paquete, pk=self.kwargs["paquete_id"])
        return contexto

    def get_serializer(self, *args, **kwargs):
        kwargs.setdefault("context", self.get_serializer_context())
        return self.serializer_class(*args, **kwargs)
