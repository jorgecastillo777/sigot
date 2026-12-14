from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from .permissions import es_admin


class PropietarioSerializerMixin:
    """Solo el administrador puede elegir el operador dueño de un registro."""

    def validate(self, attrs):
        attrs = super().validate(attrs)
        request = self.context.get("request")
        if request is not None and not es_admin(request.user):
            attrs.pop("operador", None)
        return attrs


class GaleriaImagenesMixin:
    """
    Agrega a un ViewSet:
      POST   /<recurso>/{id}/imagenes/            subir imagen (archivo o URL)
      DELETE /<recurso>/{id}/imagenes/{imagen_id}/ eliminar imagen
    """

    imagen_serializer_class = None
    imagen_campo_padre = None
    imagen_relacion = "imagenes"

    @action(
        detail=True, methods=["post"], url_path="imagenes", parser_classes=[MultiPartParser, FormParser, JSONParser]
    )
    def subir_imagen(self, request, pk=None):
        objeto = self.get_object()
        serializer = self.imagen_serializer_class(data=request.data, context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        imagen = serializer.save(**{self.imagen_campo_padre: objeto})
        galeria = getattr(objeto, self.imagen_relacion)
        if imagen.es_principal or galeria.count() == 1:
            galeria.exclude(pk=imagen.pk).update(es_principal=False)
            if not imagen.es_principal:
                imagen.es_principal = True
                imagen.save(update_fields=["es_principal"])
        datos = self.imagen_serializer_class(imagen, context=self.get_serializer_context()).data
        return Response(datos, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["delete"], url_path=r"imagenes/(?P<imagen_id>[0-9]+)")
    def eliminar_imagen(self, request, pk=None, imagen_id=None):
        objeto = self.get_object()
        imagen = get_object_or_404(getattr(objeto, self.imagen_relacion), pk=imagen_id)
        if imagen.imagen:
            imagen.imagen.delete(save=False)
        imagen.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
