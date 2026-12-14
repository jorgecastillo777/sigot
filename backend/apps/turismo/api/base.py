"""Clases genéricas de la API: permisos, visibilidad pública y vistas anidadas reutilizables.

Las reglas de visibilidad son las mismas políticas RLS del script de Supabase, con los permisos de SIGOT:
- Visitante o cliente: catálogos, territorio, prestadores activos y recorridos PUBLICADOS (solo lectura).
- Gestor (permiso "turismo.gestionar": operador turístico y administrador): lee y escribe todo.
- Catálogos y territorio: solo con el permiso "turismo.catalogos" (administrador).
"""

from django.shortcuts import get_object_or_404
from rest_framework import mixins, permissions, serializers, viewsets
from rest_framework.response import Response

from ..models import PrestadorTuristico, Recorrido

PUBLICADO = "PUBLICADO"


def es_gestor(usuario) -> bool:
    return usuario.is_authenticated and usuario.tiene_permiso("turismo.gestionar")


class EsGestor(permissions.BasePermission):
    """Solo quien tiene el permiso turismo.gestionar (lectura y escritura)."""

    def has_permission(self, request, view):
        return es_gestor(request.user)


class LecturaPublica(permissions.BasePermission):
    """Cualquiera lee (lo visible lo filtra la consulta); escribir exige ser gestor."""

    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS or es_gestor(request.user)


class AdministraCatalogos(permissions.BasePermission):
    """Lectura libre; crear, editar o borrar solo con el permiso turismo.catalogos."""

    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS or (
            request.user.is_authenticated and request.user.tiene_permiso("turismo.catalogos")
        )


def recorridos_visibles(usuario):
    consulta = Recorrido.objects.all()
    return consulta if es_gestor(usuario) else consulta.filter(estado__codigo=PUBLICADO)


def prestadores_visibles(usuario):
    consulta = PrestadorTuristico.objects.all()
    return consulta if es_gestor(usuario) else consulta.filter(esta_activo=True)


class VisibilidadMixin:
    """Filtra lo que ve quien no es gestor. `filtro_publico` es el filtro del ORM a aplicar;
    si es None, el recurso es privado (solo gestores, incluso para leer)."""

    filtro_publico: dict | None = {}

    def get_permissions(self):
        return [EsGestor()] if self.filtro_publico is None else [LecturaPublica()]

    def get_queryset(self):
        consulta = super().get_queryset()
        if not es_gestor(self.request.user) and self.filtro_publico:
            consulta = consulta.filter(**self.filtro_publico)
        return consulta


# ---------- Hijos anidados: /api/v1/turismo/<padres>/<id>/<ruta>/ ----------
class HijoAnidadoMixin(VisibilidadMixin):
    """Base de las vistas anidadas. `padre` es el nombre del campo FK hacia el dueño."""

    padre = "recorrido"

    def obtener_padre(self):
        visibles = recorridos_visibles if self.padre == "recorrido" else prestadores_visibles
        return get_object_or_404(visibles(self.request.user), pk=self.kwargs["padre_id"])

    def get_queryset(self):
        self.obtener_padre()  # 404 si el dueño no existe o no es visible
        return super().get_queryset().filter(**{f"{self.padre}_id": self.kwargs["padre_id"]})

    def perform_create(self, serializer):
        serializer.save(**{self.padre: self.obtener_padre()})


class RelacionViewSet(HijoAnidadoMixin, viewsets.ModelViewSet):
    """Tablas de llave compuesta (padre + elemento), p. ej. .../recorridos/1/ejes-tematicos/3/.
    El elemento no se cambia al editar: para cambiarlo se borra y se crea de nuevo."""

    elemento = ""
    pagination_class = None

    def get_object(self):
        objeto = get_object_or_404(self.get_queryset(), **{f"{self.elemento}_id": self.kwargs["elemento_id"]})
        self.check_object_permissions(self.request, objeto)
        return objeto


class FichaViewSet(HijoAnidadoMixin, mixins.RetrieveModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet):
    """Tablas 1:1 del recorrido (ubicación, caracterización, condición comercial).
    GET la consulta; PUT la crea o reemplaza; PATCH la modifica; DELETE la elimina."""

    def get_object(self):
        objeto = get_object_or_404(self.get_queryset())
        self.check_object_permissions(self.request, objeto)
        return objeto

    def update(self, request, *args, **kwargs):
        parcial = kwargs.pop("partial", False)
        existente = self.get_queryset().first()
        if existente is None and parcial:
            self.get_object()  # PATCH sobre una ficha que no existe: 404
        serializer = self.get_serializer(existente, data=request.data, partial=parcial)
        serializer.is_valid(raise_exception=True)
        if existente is None:
            self.perform_create(serializer)
            return Response(serializer.data, status=201)
        serializer.save()
        return Response(serializer.data)

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, partial=True, **kwargs)


def relacion(modelo, elemento, extras=(), padre="recorrido", publico=True):
    """Crea el serializer y la vista de una tabla de llave compuesta en una sola línea."""

    claves = [c for c in extras if modelo._meta.get_field(c).is_relation]  # p. ej. nivel -> nivel_nombre
    nombres = {f"{c}_nombre": serializers.StringRelatedField(source=c, read_only=True) for c in claves}

    class Meta:
        model = modelo
        fields = ["id", elemento, "nombre", *extras, *nombres]

    class Base(serializers.ModelSerializer):
        id = serializers.IntegerField(source=f"{elemento}_id", read_only=True)  # id del elemento (para la URL)
        nombre = serializers.StringRelatedField(source=elemento, read_only=True)

        def get_fields(self):
            campos = super().get_fields()
            if self.instance is not None:  # al editar, el elemento queda fijo
                campos[elemento].read_only = True
            return campos

    Serializador = type(f"{modelo.__name__}Serializer", (Base,), {**nombres, "Meta": Meta})
    return type(
        f"{modelo.__name__}ViewSet",
        (RelacionViewSet,),
        {
            "queryset": modelo.objects.select_related(elemento, *claves),
            "serializer_class": Serializador,
            "padre": padre,
            "elemento": elemento,
            "filtro_publico": {} if publico else None,
        },
    )
