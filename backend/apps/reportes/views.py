from django.http import HttpResponse
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, serializers
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.comun.permissions import es_admin, operador_de, tiene_permiso

from . import consultas, exportadores
from .models import ReporteGenerado

TIPOS_CONTENIDO = {
    "pdf": ("application/pdf", "pdf", ReporteGenerado.PDF),
    "xlsx": ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "xlsx", ReporteGenerado.EXCEL),
}


def alcance(usuario):
    """El administrador ve todo (None); el operador solo lo de su empresa."""
    if not tiene_permiso(usuario, "reportes.ver"):
        raise PermissionDenied("No tiene permiso para consultar reportes.")
    if es_admin(usuario):
        return None
    operador = operador_de(usuario)
    if operador is None:
        raise PermissionDenied("Registre los datos de su empresa para ver reportes.")
    return operador


class DashboardView(APIView):
    """Indicadores del panel principal (administrador: globales; operador: de su empresa)."""

    permission_classes = [IsAuthenticated]

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response(consultas.dashboard(alcance(request.user)))


class ReporteView(APIView):
    """
    GET /reportes/<tipo>/?fecha_desde=AAAA-MM-DD&fecha_hasta=AAAA-MM-DD[&formato=pdf|xlsx]
    tipos: reservas, ingresos (agrupar=mes|paquete|operador), paquetes-mas-vendidos, clientes,
    actividades, capacitaciones
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses=OpenApiTypes.OBJECT,
        parameters=[
            OpenApiParameter("fecha_desde", OpenApiTypes.DATE),
            OpenApiParameter("fecha_hasta", OpenApiTypes.DATE),
            OpenApiParameter("formato", OpenApiTypes.STR, enum=["pdf", "xlsx"]),
            OpenApiParameter("estado", OpenApiTypes.STR),
            OpenApiParameter("agrupar", OpenApiTypes.STR, enum=["mes", "paquete", "operador"]),
        ],
    )
    def get(self, request, tipo):
        funcion = consultas.REPORTES.get(tipo)
        if funcion is None:
            raise NotFound("Reporte no encontrado.")
        operador = alcance(request.user)
        if tipo in consultas.SOLO_ADMIN and operador is not None:
            raise PermissionDenied("Este reporte es solo para el administrador.")
        parametros = request.query_params.dict()
        reporte = funcion(operador, parametros)
        desde, hasta = consultas.rango_fechas(parametros)
        reporte["filtros"] = {"fecha_desde": desde, "fecha_hasta": hasta}

        formato = parametros.get("formato")
        if formato not in TIPOS_CONTENIDO:
            return Response(reporte)
        filtros = {**parametros, "fecha_desde": str(desde), "fecha_hasta": str(hasta)}
        contenido = exportadores.a_pdf(reporte, filtros) if formato == "pdf" else exportadores.a_excel(reporte, filtros)
        tipo_mime, extension, formato_bd = TIPOS_CONTENIDO[formato]
        ReporteGenerado.objects.create(tipo=tipo, formato=formato_bd, filtros=filtros, generado_por=request.user)
        respuesta = HttpResponse(contenido, content_type=tipo_mime)
        nombre = f"sigot-{tipo}-{timezone.localdate():%Y%m%d}.{extension}"
        respuesta["Content-Disposition"] = f'attachment; filename="{nombre}"'
        return respuesta


class ReporteGeneradoSerializer(serializers.ModelSerializer):
    generado_por = serializers.CharField(source="generado_por.nombre_completo", read_only=True, default=None)

    class Meta:
        model = ReporteGenerado
        fields = ["id", "tipo", "formato", "filtros", "generado_por", "fecha"]


class HistorialReportesView(generics.ListAPIView):
    """Reportes exportados (el operador ve los suyos; el administrador, todos)."""

    serializer_class = ReporteGeneradoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return ReporteGenerado.objects.none()
        operador = alcance(self.request.user)
        consulta = ReporteGenerado.objects.select_related("generado_por")
        return consulta if operador is None else consulta.filter(generado_por=self.request.user)
