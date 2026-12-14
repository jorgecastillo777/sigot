"""API de recorridos (ficha técnica FT-TN-MV-01): el recorrido, sus fichas 1:1, partes y relaciones."""

from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .. import servicios
from ..models import (
    ArticulacionPotencial,
    AvanceAlistamiento,
    Estacion,
    EstadoRecorrido,
    MomentoDestacado,
    PortafolioRecorrido,
    Recorrido,
    RecorridoAlistamiento,
    RecorridoCaracterizacion,
    RecorridoCondicionComercial,
    RecorridoEjeTematico,
    RecorridoEntidadEmergencia,
    RecorridoEquipamiento,
    RecorridoPerfilTalento,
    RecorridoPrestadorAliado,
    RecorridoPublicoObjetivo,
    RecorridoRequisitoLegal,
    RecorridoRiesgo,
    RecorridoServicioIncluido,
    RecorridoSostenibilidad,
    RecorridoTemporada,
    RecorridoTipoAccesoVial,
    RecorridoUbicacion,
    Tarifa,
)
from .base import (
    PUBLICADO,
    EsGestor,
    FichaViewSet,
    LecturaPublica,
    VisibilidadMixin,
    es_gestor,
    recorridos_visibles,
    relacion,
)

SOLO_PUBLICADOS = {"recorrido__estado__codigo": PUBLICADO}


# ---------- Recorrido ----------
class RecorridoSerializer(serializers.ModelSerializer):
    modalidad_nombre = serializers.StringRelatedField(source="modalidad", read_only=True)
    estado_codigo = serializers.SlugRelatedField(source="estado", slug_field="codigo", read_only=True)
    prestador_lider_nombre = serializers.StringRelatedField(source="prestador_lider", read_only=True)

    class Meta:
        model = Recorrido
        fields = "__all__"
        read_only_fields = ["estado"]  # se cambia con la acción cambiar-estado (valida antes de publicar)


class EstadoSerializer(serializers.Serializer):
    estado = serializers.CharField(help_text="BORRADOR, VALIDADO, PUBLICADO o INACTIVO")


class CotizacionSerializer(serializers.Serializer):
    recorrido = serializers.CharField()
    tipo_tarifa = serializers.CharField()
    visitantes = serializers.IntegerField()
    valor_por_persona = serializers.DecimalField(max_digits=12, decimal_places=2)
    total = serializers.DecimalField(max_digits=14, decimal_places=2)
    porcentaje_anticipo = serializers.DecimalField(max_digits=5, decimal_places=2)
    anticipo = serializers.DecimalField(max_digits=14, decimal_places=2)
    id_tarifa = serializers.IntegerField()


class RecorridoViewSet(viewsets.ModelViewSet):
    """Visitantes y clientes: solo recorridos PUBLICADOS. Gestores: todos."""

    serializer_class = RecorridoSerializer
    permission_classes = [LecturaPublica]
    filterset_fields = {"estado__codigo": ["exact"], "modalidad": ["exact"], "prestador_lider": ["exact"]}
    search_fields = ["nombre_comercial", "eslogan"]
    ordering_fields = ["nombre_comercial", "creado_en"]

    def get_queryset(self):
        return recorridos_visibles(self.request.user).select_related("modalidad", "estado", "prestador_lider")

    def perform_create(self, serializer):
        serializer.save(estado=EstadoRecorrido.objects.get(codigo="BORRADOR"))  # todo recorrido nace en borrador

    @extend_schema(responses=None, summary="Ficha técnica completa del recorrido con todas sus secciones")
    @action(detail=True)
    def ficha(self, request, pk=None):
        recorrido = self.get_object()
        datos = {"recorrido": RecorridoSerializer(recorrido).data}
        for nombre, (vista, publico) in SECCIONES_FICHA.items():
            if publico or es_gestor(request.user):
                consulta = vista.queryset.filter(recorrido=recorrido)
                datos[nombre] = vista.serializer_class(consulta, many=True).data
        for nombre, modelo, serializador in FICHAS_1A1:
            objeto = modelo.objects.filter(recorrido=recorrido).first()
            datos[nombre] = serializador(objeto).data if objeto else None
        return Response(datos)

    @extend_schema(
        request=EstadoSerializer,
        responses=RecorridoSerializer,
        summary="Cambia el estado (para PUBLICADO exige la ficha mínima completa)",
    )
    @action(detail=True, methods=["post"], url_path="cambiar-estado", permission_classes=[EsGestor])
    def cambiar_estado(self, request, pk=None):
        entrada = EstadoSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        recorrido = servicios.cambiar_estado(self.get_object(), entrada.validated_data["estado"].upper())
        return Response(RecorridoSerializer(recorrido).data)

    @extend_schema(
        parameters=[
            OpenApiParameter("visitantes", int, required=True),
            OpenApiParameter("tipo", str, description="Código de cat_tipo_tarifa"),
        ],
        responses=CotizacionSerializer,
        summary="Calcula el precio de un grupo con la tarifa vigente",
    )
    @action(detail=True)
    def cotizar(self, request, pk=None):
        try:
            visitantes = int(request.query_params.get("visitantes", ""))
        except ValueError:
            raise serializers.ValidationError({"visitantes": ["Indique un número entero."]}) from None
        tipo = request.query_params.get("tipo", "PUBLICO_POR_PERSONA").upper()
        cotizacion = servicios.cotizar(self.get_object(), visitantes, tipo)
        return Response(CotizacionSerializer(cotizacion).data)

    @extend_schema(responses=None, summary="Avance del alistamiento y lo que falta para publicar")
    @action(detail=True, permission_classes=[EsGestor])
    def avance(self, request, pk=None):
        recorrido = self.get_object()
        avance = AvanceAlistamiento.objects.get(recorrido=recorrido)
        porcentaje = round(100 * avance.items_cumplidos / avance.items_totales) if avance.items_totales else 0
        return Response(
            {
                "items_cumplidos": avance.items_cumplidos,
                "items_totales": avance.items_totales,
                "porcentaje": porcentaje,
                "pendientes": list(
                    recorrido.alistamiento.filter(esta_cumplido=False).values_list("item__nombre", flat=True)
                ),
                "faltantes_para_publicar": servicios.faltantes_para_publicar(recorrido),
            }
        )


# ---------- Portafolio (vista vw_portafolio_recorrido) ----------
class PortafolioSerializer(serializers.ModelSerializer):
    id_recorrido = serializers.IntegerField(source="recorrido_id", read_only=True)

    class Meta:
        model = PortafolioRecorrido
        exclude = ["recorrido"]


class PortafolioViewSet(viewsets.ReadOnlyModelViewSet):
    """Catálogo comercial resumido, listo para mostrar en el frontend."""

    serializer_class = PortafolioSerializer
    lookup_field = "recorrido"
    permission_classes = [permissions.AllowAny]
    search_fields = ["nombre", "prestador_lider", "modalidad"]
    ordering_fields = ["nombre", "tarifa_desde_cop", "duracion_minutos"]

    def get_queryset(self):
        consulta = PortafolioRecorrido.objects.all()
        if not es_gestor(self.request.user):
            consulta = consulta.filter(recorrido__estado__codigo=PUBLICADO)
        return consulta


# ---------- Fichas 1:1: .../recorridos/<id>/ubicacion/ ----------
def ficha_1a1(modelo):
    class Meta:
        model = modelo
        exclude = ["recorrido"]

    claves = [c.name for c in modelo._meta.fields if c.is_relation and c.name != "recorrido"]
    nombres = {f"{c}_nombre": serializers.StringRelatedField(source=c, read_only=True) for c in claves}
    Serializador = type(f"{modelo.__name__}Serializer", (serializers.ModelSerializer,), {**nombres, "Meta": Meta})
    vista = type(
        f"{modelo.__name__}ViewSet",
        (FichaViewSet,),
        {"queryset": modelo.objects.all(), "serializer_class": Serializador},
    )
    return vista, Serializador


FICHAS_1A1 = []
RECORRIDO_FICHAS = {}
for _ruta, _modelo in [
    ("ubicacion", RecorridoUbicacion),
    ("caracterizacion", RecorridoCaracterizacion),
    ("condicion-comercial", RecorridoCondicionComercial),
]:
    RECORRIDO_FICHAS[_ruta], _serializador = ficha_1a1(_modelo)
    FICHAS_1A1.append((_ruta.replace("-", "_"), _modelo, _serializador))


# ---------- Partes con id propio (rutas planas filtrables por ?recorrido=) ----------
def parte(modelo, publico=True, relacionados=()):
    class Meta:
        model = modelo
        fields = "__all__"

    # Además de los ids, cada relación se devuelve con su nombre legible (p. ej. tipo_nombre).
    nombres = {
        f"{campo}_nombre": serializers.StringRelatedField(source=campo, read_only=True)
        for campo in ["recorrido", *relacionados]
    }
    Serializador = type(f"{modelo.__name__}Serializer", (serializers.ModelSerializer,), {**nombres, "Meta": Meta})
    return type(
        f"{modelo.__name__}ViewSet",
        (VisibilidadMixin, viewsets.ModelViewSet),
        {
            "queryset": modelo.objects.select_related(*relacionados),
            "serializer_class": Serializador,
            "filtro_publico": SOLO_PUBLICADOS if publico else None,
            "filterset_fields": ["recorrido"],
        },
    )


RECORRIDO_PARTES = {
    "estaciones": parte(Estacion, relacionados=["tipo"]),
    "tarifas": parte(Tarifa, relacionados=["tipo"]),
    "momentos-destacados": parte(MomentoDestacado),
    "articulaciones-potenciales": parte(ArticulacionPotencial, publico=False, relacionados=["prestador"]),
}


# ---------- Relaciones N:M: .../recorridos/<id>/<ruta>/<id_elemento>/ ----------
RECORRIDO_RELACIONES = {
    "aliados": relacion(RecorridoPrestadorAliado, "prestador", ["rol_servicio"]),
    "ejes-tematicos": relacion(RecorridoEjeTematico, "eje_tematico", ["detalle"]),
    "accesos-viales": relacion(RecorridoTipoAccesoVial, "tipo_acceso_vial"),
    "temporadas": relacion(RecorridoTemporada, "temporada"),
    "publicos-objetivo": relacion(RecorridoPublicoObjetivo, "publico_objetivo"),
    "servicios-incluidos": relacion(RecorridoServicioIncluido, "servicio_incluido", ["detalle"]),
    "talento-humano": relacion(RecorridoPerfilTalento, "perfil", ["cantidad_personas"]),
    "equipamiento": relacion(RecorridoEquipamiento, "equipamiento", ["detalle"]),
    "sostenibilidad": relacion(RecorridoSostenibilidad, "criterio", ["esta_cumplido", "detalle"]),
    "entidades-emergencia": relacion(RecorridoEntidadEmergencia, "entidad", ["tiempo_traslado_minutos"]),
    # Privadas (gestión interna del riesgo y la legalidad)
    "riesgos": relacion(
        RecorridoRiesgo, "riesgo", ["nivel", "medidas_preventivas", "protocolo_reaccion"], publico=False
    ),
    "requisitos-legales": relacion(RecorridoRequisitoLegal, "requisito", ["esta_cumplido"], publico=False),
    "alistamiento": relacion(RecorridoAlistamiento, "item", ["esta_cumplido", "fecha_cumplimiento"], publico=False),
}

# Secciones de la ficha completa: nombre -> (vista, ¿visible para visitantes?)
SECCIONES_FICHA = {
    ruta.replace("-", "_"): (vista, vista.filtro_publico is not None)
    for ruta, vista in {**RECORRIDO_PARTES, **RECORRIDO_RELACIONES}.items()
}
