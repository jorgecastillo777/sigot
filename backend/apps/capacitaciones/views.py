from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_filters import rest_framework as filtros
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.comun.permissions import PermisoPorRol, es_admin, tiene_permiso
from apps.usuarios.models import Rol

from .models import Capacitacion, Participante
from .serializers import (
    AgregarParticipanteSerializer,
    AsistenciaSerializer,
    CapacitacionSerializer,
    MiCapacitacionSerializer,
    ParticipanteSerializer,
)

PUBLICO_POR_ROL = {Rol.OPERADOR: Capacitacion.OPERADORES, Rol.CLIENTE: Capacitacion.CLIENTES}


def publico_permitido(capacitacion, usuario):
    if capacitacion.dirigida_a == Capacitacion.TODOS or es_admin(usuario):
        return True
    return PUBLICO_POR_ROL.get(usuario.codigo_rol) == capacitacion.dirigida_a


def validar_inscripcion(capacitacion, usuario):
    if capacitacion.estado != Capacitacion.PROGRAMADA:
        raise ValidationError("La capacitación no está abierta para inscripciones.")
    if not publico_permitido(capacitacion, usuario):
        raise ValidationError("Esta capacitación está dirigida a otro tipo de usuario.")
    if capacitacion.participantes.filter(usuario=usuario).exists():
        raise ValidationError("El usuario ya está inscrito en esta capacitación.")
    if capacitacion.participantes.count() >= capacitacion.cupo:
        raise ValidationError("No hay cupos disponibles.")


class CapacitacionFilter(filtros.FilterSet):
    fecha_desde = filtros.DateFilter(field_name="fecha", lookup_expr="gte")
    fecha_hasta = filtros.DateFilter(field_name="fecha", lookup_expr="lte")

    class Meta:
        model = Capacitacion
        fields = ["estado", "modalidad", "dirigida_a", "fecha_desde", "fecha_hasta"]


class CapacitacionViewSet(viewsets.ModelViewSet):
    """Capacitaciones: el administrador las gestiona; operadores y clientes se inscriben y ven su historial."""

    serializer_class = CapacitacionSerializer
    permission_classes = [PermisoPorRol]
    permiso_lectura = "autenticado"
    permiso_escritura = "capacitaciones.gestionar"
    filterset_class = CapacitacionFilter
    search_fields = ["titulo", "instructor", "descripcion"]
    ordering_fields = ["fecha", "titulo"]

    def get_queryset(self):
        consulta = Capacitacion.objects.prefetch_related("participantes")
        usuario = self.request.user
        if tiene_permiso(usuario, "capacitaciones.gestionar"):
            return consulta
        publico = PUBLICO_POR_ROL.get(getattr(usuario, "codigo_rol", None))
        return consulta.filter(Q(dirigida_a=Capacitacion.TODOS) | Q(dirigida_a=publico))

    def perform_create(self, serializer):
        serializer.save(creada_por=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def inscribirse(self, request, pk=None):
        if not tiene_permiso(request.user, "capacitaciones.inscribirse"):
            raise PermissionDenied("Su rol no puede inscribirse en capacitaciones.")
        capacitacion = self.get_object()
        if capacitacion.fecha < timezone.localdate():
            raise ValidationError("La capacitación ya se realizó.")
        with transaction.atomic():
            capacitacion = Capacitacion.objects.select_for_update().get(pk=capacitacion.pk)
            validar_inscripcion(capacitacion, request.user)
            Participante.objects.create(capacitacion=capacitacion, usuario=request.user)
        return Response(self.get_serializer(self.get_object()).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="cancelar-inscripcion", permission_classes=[IsAuthenticated])
    def cancelar_inscripcion(self, request, pk=None):
        capacitacion = self.get_object()
        if capacitacion.fecha < timezone.localdate():
            raise ValidationError("No se puede cancelar la inscripción de una capacitación ya realizada.")
        eliminados, _ = capacitacion.participantes.filter(usuario=request.user).delete()
        if not eliminados:
            raise ValidationError("No está inscrito en esta capacitación.")
        return Response(self.get_serializer(self.get_object()).data)

    @action(detail=True, methods=["get", "post"])
    def participantes(self, request, pk=None):
        """GET lista los participantes; POST agrega un usuario (solo administrador)."""
        if not tiene_permiso(request.user, "capacitaciones.gestionar"):
            raise PermissionDenied()
        capacitacion = self.get_object()
        if request.method == "GET":
            consulta = capacitacion.participantes.select_related("usuario__rol")
            return Response(ParticipanteSerializer(consulta, many=True).data)
        serializer = AgregarParticipanteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            capacitacion = Capacitacion.objects.select_for_update().get(pk=capacitacion.pk)
            validar_inscripcion(capacitacion, serializer.validated_data["usuario"])
            participante = Participante.objects.create(
                capacitacion=capacitacion, usuario=serializer.validated_data["usuario"]
            )
        return Response(ParticipanteSerializer(participante).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["delete"], url_path=r"participantes/(?P<participante_id>[0-9]+)")
    def eliminar_participante(self, request, pk=None, participante_id=None):
        capacitacion = self.get_object()
        get_object_or_404(capacitacion.participantes, pk=participante_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"])
    def asistencia(self, request, pk=None):
        """Registra la asistencia: [{"participante": id, "asistio": true}, ...]"""
        capacitacion = self.get_object()
        if capacitacion.fecha > timezone.localdate():
            raise ValidationError("La asistencia se registra el día de la capacitación o después.")
        serializer = AsistenciaSerializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)
        participantes = {p.id: p for p in capacitacion.participantes.all()}
        with transaction.atomic():
            for registro in serializer.validated_data:
                participante = participantes.get(registro["participante"])
                if participante is None:
                    raise ValidationError(
                        f"El participante {registro['participante']} no pertenece a esta capacitación."
                    )
                participante.asistio = registro["asistio"]
                participante.observaciones = registro["observaciones"]
                participante.save(update_fields=["asistio", "observaciones"])
        return Response(
            ParticipanteSerializer(capacitacion.participantes.select_related("usuario__rol"), many=True).data
        )

    @action(detail=False, methods=["get"], url_path="mis-capacitaciones", permission_classes=[IsAuthenticated])
    def mis_capacitaciones(self, request):
        """Historial de capacitaciones del usuario autenticado, con su asistencia."""
        consulta = (
            Participante.objects.filter(usuario=request.user)
            .select_related("capacitacion")
            .prefetch_related("capacitacion__participantes")
            .order_by("-capacitacion__fecha")
        )
        return Response(MiCapacitacionSerializer(consulta, many=True, context={"request": request}).data)
