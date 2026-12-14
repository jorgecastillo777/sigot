"""API de los formularios oficiales (formato Word llevado a la web). Solo gestores (turismo.gestionar).

GET  /turismo/formularios/opciones/                     catálogos de ambos formularios en una consulta
GET  /turismo/formularios/portafolio/?recorrido=<id>    FRM-POR-MV-02 diligenciado (o ?prestador=<id>, o vacío)
POST /turismo/formularios/portafolio/                   guarda los bloques A-D en una sola transacción
GET  /turismo/formularios/ficha-tecnica/?recorrido=<id> FT-TN-MV-01 diligenciada (o vacía)
POST /turismo/formularios/ficha-tecnica/                guarda las secciones 1-6 en una sola transacción
"""

from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import validate_email
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .. import formularios
from ..models import (
    Corregimiento,
    Municipio,
    NivelDificultad,
    PrestadorTuristico,
    Recorrido,
    TipoEntidadEmergencia,
    TipoEstacion,
    Vereda,
)
from .base import EsGestor

HISTORIA_MAX = 600


def error(campo, mensaje):
    raise serializers.ValidationError({campo: [mensaje]})


class TarifaFila(serializers.Serializer):
    desde = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    hasta = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    valor = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0)

    def validate(self, fila):
        if fila.get("desde") and fila.get("hasta") and fila["hasta"] < fila["desde"]:
            raise serializers.ValidationError("El rango «hasta» debe ser mayor o igual que «desde».")
        return fila


def validar_rangos(filas, campo="tarifas_persona"):
    """Los rangos de visitantes de las tarifas no pueden repetirse ni cruzarse."""
    rangos = sorted((f.get("desde") or 1, f.get("hasta") or 10_000) for f in filas)
    for (_, fin), (inicio, _) in zip(rangos, rangos[1:], strict=False):
        if inicio <= fin:
            error(campo, "Los rangos de visitantes de las tarifas se cruzan; revíselos.")


class Comun(serializers.Serializer):
    """Campos y reglas que comparten los dos formularios."""

    fecha = serializers.DateField(required=False)
    duracion_minutos = serializers.IntegerField(min_value=1, max_value=1440, required=False, allow_null=True)
    nivel_dificultad = serializers.SlugRelatedField(
        slug_field="codigo", queryset=NivelDificultad.objects.all(), required=False, allow_null=True
    )
    hora_inicio = serializers.TimeField(required=False, allow_null=True)
    hora_fin = serializers.TimeField(required=False, allow_null=True)
    grupo_min = serializers.IntegerField(min_value=1, max_value=500, required=False, allow_null=True)
    grupo_max = serializers.IntegerField(min_value=1, max_value=500, required=False, allow_null=True)
    servicios_incluidos = serializers.DictField(
        child=serializers.CharField(allow_blank=True, max_length=250), required=False
    )
    no_incluye = serializers.CharField(allow_blank=True, required=False)
    tarifas_persona = TarifaFila(many=True, required=False)
    porcentaje_anticipo = serializers.DecimalField(
        max_digits=5, decimal_places=2, min_value=0, max_value=100, required=False, allow_null=True
    )
    dias_anticipacion = serializers.IntegerField(min_value=0, max_value=365, required=False, allow_null=True)

    def to_internal_value(self, data):
        datos = super().to_internal_value(data)
        if datos.get("nivel_dificultad") is not None:
            datos["nivel_dificultad"] = datos["nivel_dificultad"].codigo
        return datos

    def validar_comun(self, d):
        if d.get("grupo_min") and d.get("grupo_max") and d["grupo_max"] < d["grupo_min"]:
            error("grupo_max", "El máximo de personas debe ser mayor o igual que el mínimo.")
        if d.get("hora_inicio") and d.get("hora_fin") and d["hora_fin"] <= d["hora_inicio"]:
            error("hora_fin", "La hora final debe ser posterior a la hora de inicio.")
        if not d.get("tarifas_persona"):
            error("tarifas_persona", "Registre al menos una tarifa por persona.")
        validar_rangos(d["tarifas_persona"])
        if "OTRO" in d.get("servicios_incluidos", {}) and not d["servicios_incluidos"]["OTRO"].strip():
            error("servicios_incluidos", "Especifique cuál es el «Otro» servicio incluido.")


# ---------- FRM-POR-MV-02 ----------
class Respaldo(serializers.Serializer):
    marcado = serializers.BooleanField(default=False)
    identificador = serializers.CharField(allow_blank=True, required=False, max_length=150)


class PortafolioSerializer(Comun):
    prestador_id = serializers.IntegerField(required=False, allow_null=True)
    recorrido_id = serializers.IntegerField(required=False, allow_null=True)
    numero_registro = serializers.CharField(allow_blank=True, required=False, max_length=30)
    # Bloque A
    nombre_comercial = serializers.CharField(max_length=150)
    representante_nombre = serializers.CharField(max_length=150)
    representante_documento = serializers.RegexField(
        r"^\d{5,15}$", allow_blank=True, required=False, error_messages={"invalid": "Solo números, de 5 a 15 dígitos."}
    )
    cargo_representante = serializers.CharField(allow_blank=True, required=False, max_length=100)
    respaldos = serializers.DictField(child=Respaldo(), required=False)
    canales = serializers.DictField(child=serializers.CharField(allow_blank=True, max_length=200), required=False)
    municipio = serializers.PrimaryKeyRelatedField(queryset=Municipio.objects.all())
    corregimiento = serializers.PrimaryKeyRelatedField(
        queryset=Corregimiento.objects.all(), required=False, allow_null=True
    )
    vereda = serializers.PrimaryKeyRelatedField(queryset=Vereda.objects.all(), required=False, allow_null=True)
    historia = serializers.CharField(allow_blank=True, required=False, max_length=HISTORIA_MAX)
    propuesta_valor = serializers.CharField(allow_blank=True, required=False)
    # Bloque B
    recorrido_nombre = serializers.CharField(max_length=150)
    eslogan = serializers.CharField(allow_blank=True, required=False, max_length=250)
    modalidad = serializers.ChoiceField(choices=["INDIVIDUAL", "ARTICULADO"])
    aliados = serializers.ListField(child=serializers.IntegerField(), required=False)
    descripcion = serializers.CharField(allow_blank=True, required=False)
    momentos = serializers.ListField(
        child=serializers.CharField(allow_blank=True, max_length=300), required=False, max_length=3
    )
    punto_encuentro = serializers.CharField(allow_blank=True, required=False, max_length=250)
    recomendaciones = serializers.CharField(allow_blank=True, required=False)
    tarifa_grupo_especial = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=0, required=False, allow_null=True
    )
    grupo_especial_desde = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    politica_reserva = serializers.CharField(allow_blank=True, required=False)
    # Bloque C
    ofertas = serializers.DictField(child=serializers.CharField(allow_blank=True, max_length=250), required=False)
    articulacion = serializers.CharField(allow_blank=True, required=False, max_length=300)
    # Bloque D
    tiene_logo = serializers.BooleanField(default=False)
    colores_marca = serializers.CharField(allow_blank=True, required=False, max_length=200)
    fotos = serializers.DictField(child=serializers.IntegerField(min_value=0, max_value=1000), required=False)
    autoriza_imagen = serializers.BooleanField(default=False)
    acepta_declaracion = serializers.BooleanField(default=False)
    firmante_nombre = serializers.CharField(allow_blank=True, required=False, max_length=150)

    def validate(self, d):
        self.validar_comun(d)
        prestador = recorrido = None
        if d.get("prestador_id"):
            prestador = get_object_or_404(PrestadorTuristico, pk=d["prestador_id"])
        if d.get("recorrido_id"):
            recorrido = get_object_or_404(Recorrido, pk=d["recorrido_id"])
            if prestador and recorrido.prestador_lider_id != prestador.id:
                error("recorrido_id", "El recorrido debe ser liderado por este prestador.")
            prestador = prestador or recorrido.prestador_lider
        d["prestador"], d["recorrido"] = prestador, recorrido

        rnt = (d.get("numero_registro") or "").strip()
        if (
            rnt
            and PrestadorTuristico.objects.filter(numero_registro=rnt)
            .exclude(pk=getattr(prestador, "pk", None))
            .exists()
        ):
            error("numero_registro", "Ya existe otro prestador con ese número de registro (RNT).")
        respaldos = d.get("respaldos", {})
        for codigo, respaldo in respaldos.items():
            if (
                respaldo.get("marcado")
                and codigo in ("RNT", "CAMARA_COMERCIO", "TARJETA_GUIA")
                and not (respaldo.get("identificador") or "").strip()
            ):
                error("respaldos", "Escriba el número o identificador de cada respaldo marcado.")
        canales = {c: (v or "").strip() for c, v in d.get("canales", {}).items()}
        if not any(canales.get(c) for c in ("WHATSAPP", "TELEFONO", "CORREO")):
            error("canales", "Indique al menos un WhatsApp, teléfono o correo para reservas.")
        for campo in ("WHATSAPP", "TELEFONO"):
            if canales.get(campo) and not canales[campo].replace(" ", "").lstrip("+").isdigit():
                error("canales", "El WhatsApp y el teléfono solo admiten números (y + al inicio).")
        if canales.get("CORREO"):
            try:
                validate_email(canales["CORREO"])
            except DjangoValidationError:
                error("canales", "Correo electrónico no válido.")
        if d.get("corregimiento") and d["corregimiento"].municipio_id != d["municipio"].id:
            error("corregimiento", "El corregimiento no pertenece al municipio elegido.")
        if d.get("vereda"):
            if d["vereda"].municipio_id != d["municipio"].id:
                error("vereda", "La vereda no pertenece al municipio elegido.")
            if d.get("corregimiento") and d["vereda"].corregimiento_id not in (None, d["corregimiento"].id):
                error("vereda", "La vereda no pertenece al corregimiento elegido.")

        nombre = d["recorrido_nombre"].strip()
        if (
            prestador
            and Recorrido.objects.filter(prestador_lider=prestador, nombre_comercial__iexact=nombre)
            .exclude(pk=getattr(recorrido, "pk", None))
            .exists()
        ):
            error("recorrido_nombre", "Este prestador ya tiene otro recorrido con ese nombre.")
        if d["modalidad"] == "ARTICULADO":
            if not d.get("aliados"):
                error("aliados", "Un recorrido conjunto en red necesita al menos un PST aliado.")
            if prestador and prestador.id in d["aliados"]:
                error("aliados", "El prestador líder no puede ser también aliado.")
            if PrestadorTuristico.objects.filter(id__in=d["aliados"]).count() != len(set(d["aliados"])):
                error("aliados", "Alguno de los aliados no existe.")
        if not [m for m in d.get("momentos", []) if m.strip()]:
            error("momentos", "Describa al menos un momento imperdible.")
        if d.get("tarifa_grupo_especial") is None and d.get("grupo_especial_desde"):
            error("tarifa_grupo_especial", "Indique la tarifa especial para grupos.")
        if "OTRO" in d.get("ofertas", {}) and not d["ofertas"]["OTRO"].strip():
            error("ofertas", "Especifique el otro servicio.")
        if d.get("fotos") and not d.get("autoriza_imagen") and sum(d["fotos"].values()) > 0:
            error("autoriza_imagen", "Para usar las fotos en el portafolio se necesita la autorización de imagen.")
        if d.get("acepta_declaracion") and not (d.get("firmante_nombre") or "").strip():
            error("firmante_nombre", "Escriba el nombre de quien firma la declaración.")
        return d


# ---------- FT-TN-MV-01 ----------
class AliadoFicha(serializers.Serializer):
    prestador = serializers.PrimaryKeyRelatedField(queryset=PrestadorTuristico.objects.all())
    rol_servicio = serializers.CharField(allow_blank=True, required=False, max_length=200)


class EstacionFicha(serializers.Serializer):
    numero_orden = serializers.IntegerField(min_value=0, max_value=50)
    tipo = serializers.SlugRelatedField(slug_field="codigo", queryset=TipoEstacion.objects.all())
    nombre = serializers.CharField(max_length=150)
    minuto_inicio = serializers.IntegerField(min_value=0, required=False, allow_null=True)
    minuto_fin = serializers.IntegerField(min_value=0, required=False, allow_null=True)
    sector_lugar = serializers.CharField(allow_blank=True, required=False, max_length=150)
    recurso_focal = serializers.CharField(allow_blank=True, required=False, max_length=300)
    tema_guion = serializers.CharField(allow_blank=True, required=False)
    tecnica_interpretativa = serializers.CharField(allow_blank=True, required=False)
    prestador_responsable = serializers.PrimaryKeyRelatedField(
        queryset=PrestadorTuristico.objects.all(), required=False, allow_null=True
    )
    apoyo_didactico = serializers.CharField(allow_blank=True, required=False, max_length=250)

    def validate(self, e):
        if (
            e.get("minuto_inicio") is not None
            and e.get("minuto_fin") is not None
            and e["minuto_fin"] < e["minuto_inicio"]
        ):
            raise serializers.ValidationError(f"Estación {e['numero_orden']}: el minuto final es menor que el inicial.")
        e["tipo"] = e["tipo"].codigo
        return e


class RiesgoFicha(serializers.Serializer):
    nivel = serializers.ChoiceField(choices=["ALTO", "MEDIO", "BAJO"])
    medidas = serializers.CharField(allow_blank=True, required=False)
    protocolo = serializers.CharField(allow_blank=True, required=False)


class EmergenciaFicha(serializers.Serializer):
    nombre = serializers.CharField(allow_blank=True, required=False, max_length=150)
    telefono = serializers.RegexField(
        r"^[0-9+ ]{3,20}$",
        allow_blank=True,
        required=False,
        error_messages={"invalid": "Teléfono no válido (solo números)."},
    )
    tiempo_traslado = serializers.IntegerField(min_value=0, max_value=1440, required=False, allow_null=True)


class FichaTecnicaSerializer(Comun):
    recorrido_id = serializers.IntegerField(required=False, allow_null=True)
    # 1
    nombre_comercial = serializers.CharField(max_length=150)
    ejes = serializers.DictField(child=serializers.CharField(allow_blank=True, max_length=150))
    modalidad = serializers.ChoiceField(choices=["INDIVIDUAL", "ARTICULADO"])
    prestador_lider = serializers.PrimaryKeyRelatedField(queryset=PrestadorTuristico.objects.all())
    aliados = AliadoFicha(many=True, required=False)
    ecosistema_sector = serializers.CharField(allow_blank=True, required=False, max_length=100)
    punto_inicio = serializers.CharField(allow_blank=True, required=False, max_length=200)
    punto_finalizacion = serializers.CharField(allow_blank=True, required=False, max_length=200)
    latitud = serializers.DecimalField(
        max_digits=9, decimal_places=6, min_value=-90, max_value=90, required=False, allow_null=True
    )
    longitud = serializers.DecimalField(
        max_digits=9, decimal_places=6, min_value=-180, max_value=180, required=False, allow_null=True
    )
    accesos = serializers.ListField(child=serializers.CharField(), required=False)
    # 2
    distancia_km = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=0, required=False, allow_null=True
    )
    altitud_minima = serializers.IntegerField(min_value=-500, max_value=6000, required=False, allow_null=True)
    altitud_maxima = serializers.IntegerField(min_value=-500, max_value=6000, required=False, allow_null=True)
    desnivel = serializers.IntegerField(min_value=0, max_value=6000, required=False, allow_null=True)
    visitantes_por_guia = serializers.IntegerField(min_value=1, max_value=100, required=False, allow_null=True)
    temporadas = serializers.ListField(child=serializers.CharField(), required=False)
    publicos = serializers.ListField(child=serializers.CharField(), required=False)
    edad_minima = serializers.IntegerField(min_value=0, max_value=99, required=False, allow_null=True)
    restricciones_medicas = serializers.CharField(allow_blank=True, required=False)
    accesibilidad = serializers.CharField(allow_blank=True, required=False)
    # 3
    relato_central = serializers.CharField(allow_blank=True, required=False)
    estaciones = EstacionFicha(many=True, required=False)
    # 4
    talento = serializers.DictField(child=serializers.IntegerField(min_value=1, max_value=50), required=False)
    equipamiento = serializers.DictField(child=serializers.CharField(allow_blank=True, max_length=200), required=False)
    indumentaria = serializers.CharField(allow_blank=True, required=False)
    # 5
    riesgos = serializers.DictField(child=RiesgoFicha(), required=False)
    requisitos = serializers.ListField(child=serializers.CharField(), required=False)
    emergencias = serializers.DictField(child=EmergenciaFicha(), required=False)
    sostenibilidad = serializers.DictField(
        child=serializers.CharField(allow_blank=True, max_length=300), required=False
    )
    # 6
    tarifa_neta = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=0, required=False, allow_null=True
    )
    comision_aliados = serializers.DecimalField(
        max_digits=5, decimal_places=2, min_value=0, max_value=100, required=False, allow_null=True
    )
    reprogramacion_clima = serializers.BooleanField(required=False, allow_null=True)
    alistamiento = serializers.ListField(child=serializers.CharField(), required=False)
    elaborado_por = serializers.CharField(max_length=150)

    def validate(self, d):
        self.validar_comun(d)
        recorrido = get_object_or_404(Recorrido, pk=d["recorrido_id"]) if d.get("recorrido_id") else None
        d["recorrido"] = recorrido
        lider = d["prestador_lider"]
        if (
            Recorrido.objects.filter(prestador_lider=lider, nombre_comercial__iexact=d["nombre_comercial"].strip())
            .exclude(pk=getattr(recorrido, "pk", None))
            .exists()
        ):
            error("nombre_comercial", "El PST líder ya tiene otro recorrido con ese nombre.")
        if not d.get("ejes"):
            error("ejes", "Marque al menos un eje temático.")
        if "OTRO" in d["ejes"] and not d["ejes"]["OTRO"].strip():
            error("ejes", "Especifique el «Otro» eje temático.")
        aliados = [a["prestador"].id for a in d.get("aliados", [])]
        if d["modalidad"] == "ARTICULADO" and not aliados:
            error("aliados", "Un recorrido articulado necesita al menos un prestador aliado.")
        if lider.id in aliados:
            error("aliados", "El PST líder no puede ser también aliado.")
        if len(aliados) != len(set(aliados)):
            error("aliados", "Hay un prestador aliado repetido.")
        if (d.get("latitud") is None) != (d.get("longitud") is None):
            error("longitud", "Escriba latitud y longitud juntas.")
        if (
            d.get("altitud_minima") is not None
            and d.get("altitud_maxima") is not None
            and d["altitud_maxima"] < d["altitud_minima"]
        ):
            error("altitud_maxima", "La altitud máxima debe ser mayor o igual que la mínima.")
        if not d.get("duracion_minutos"):
            error("duracion_minutos", "Indique la duración total del recorrido.")
        estaciones = d.get("estaciones", [])
        ordenes = [e["numero_orden"] for e in estaciones]
        if len(ordenes) != len(set(ordenes)):
            error("estaciones", "Dos estaciones tienen el mismo número.")
        if d.get("duracion_minutos") and any((e.get("minuto_fin") or 0) > d["duracion_minutos"] for e in estaciones):
            error("estaciones", "Una estación termina después de la duración total del recorrido.")
        if "OTRO" in d.get("equipamiento", {}) and not d["equipamiento"]["OTRO"].strip():
            error("equipamiento", "Especifique el «Otro» equipamiento.")
        if (
            "APORTE_CONSERVACION" in d.get("sostenibilidad", {})
            and not d["sostenibilidad"]["APORTE_CONSERVACION"].strip()
        ):
            error("sostenibilidad", "Describa la contribución directa a la conservación.")
        for tipo, e in d.get("emergencias", {}).items():
            if not TipoEntidadEmergencia.objects.filter(codigo=tipo).exists():
                error("emergencias", f"Tipo de entidad «{tipo}» no existe.")
            if (e.get("telefono") or e.get("tiempo_traslado") is not None) and not (e.get("nombre") or "").strip():
                error("emergencias", "Escriba el nombre de la entidad de emergencia.")
        return d


# ---------- Vistas ----------
def recorrido_o_prestador(request):
    recorrido = prestador = None
    if request.query_params.get("recorrido"):
        recorrido = get_object_or_404(Recorrido, pk=request.query_params["recorrido"])
    elif request.query_params.get("prestador"):
        prestador = get_object_or_404(PrestadorTuristico, pk=request.query_params["prestador"])
    return recorrido, prestador


@extend_schema(responses=None, summary="Catálogos y listas de los formularios FRM-POR-MV-02 y FT-TN-MV-01")
@api_view(["GET"])
@permission_classes([EsGestor])
def opciones(request):
    return Response(formularios.opciones_formularios())


@extend_schema(
    methods=["GET"],
    responses=None,
    summary="Formulario de portafolio FRM-POR-MV-02 diligenciado",
    parameters=[OpenApiParameter("recorrido", int), OpenApiParameter("prestador", int)],
)
@extend_schema(
    methods=["POST"],
    request=PortafolioSerializer,
    responses=None,
    summary="Guarda el formulario de portafolio (bloques A-D) en una sola transacción",
)
@api_view(["GET", "POST"])
@permission_classes([EsGestor])
def portafolio(request):
    if request.method == "GET":
        recorrido, prestador = recorrido_o_prestador(request)
        return Response(formularios.leer_portafolio(prestador, recorrido))
    entrada = PortafolioSerializer(data=request.data)
    entrada.is_valid(raise_exception=True)
    return Response(formularios.guardar_portafolio(entrada.validated_data, request.user), status=201)


@extend_schema(
    methods=["GET"],
    responses=None,
    summary="Ficha técnica FT-TN-MV-01 diligenciada",
    parameters=[OpenApiParameter("recorrido", int)],
)
@extend_schema(
    methods=["POST"],
    request=FichaTecnicaSerializer,
    responses=None,
    summary="Guarda la ficha técnica (secciones 1-6) en una sola transacción",
)
@api_view(["GET", "POST"])
@permission_classes([EsGestor])
def ficha_tecnica(request):
    if request.method == "GET":
        recorrido, _ = recorrido_o_prestador(request)
        return Response(formularios.leer_ficha(recorrido))
    entrada = FichaTecnicaSerializer(data=request.data)
    entrada.is_valid(raise_exception=True)
    return Response(formularios.guardar_ficha(entrada.validated_data, request.user), status=201)
