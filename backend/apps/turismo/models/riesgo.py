"""Secciones 6 y 7 del modelo: riesgo, legalidad, sostenibilidad, emergencias, alistamiento e instrumentos."""

from django.db import models
from django.utils import timezone

from .base import ConAuditoria, ModeloTurismo, fk, fk_padre, tabla
from .catalogos import (
    CriterioSostenibilidad,
    EstadoDiligenciamiento,
    ItemAlistamiento,
    NivelRiesgo,
    RequisitoLegal,
    Riesgo,
    TipoEntidadEmergencia,
)
from .prestadores import Municipio, Persona, PrestadorTuristico
from .recorridos import Recorrido


class RecorridoRiesgo(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "riesgo_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "riesgos")
    riesgo = fk(Riesgo, "id_riesgo")
    nivel = fk(NivelRiesgo, "id_nivel_riesgo")
    medidas_preventivas = models.TextField(blank=True, null=True)
    protocolo_reaccion = models.TextField(blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_riesgo")


class RecorridoRequisitoLegal(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "requisito_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "requisitos_legales")
    requisito = fk(RequisitoLegal, "id_requisito_legal")
    esta_cumplido = models.BooleanField(default=False)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_requisito_legal")


class RecorridoSostenibilidad(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "criterio_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "sostenibilidad")
    criterio = fk(CriterioSostenibilidad, "id_criterio_sostenibilidad")
    esta_cumplido = models.BooleanField(default=True)
    detalle = models.CharField(max_length=300, blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_sostenibilidad")


class EntidadEmergencia(ConAuditoria):
    id = models.AutoField(primary_key=True, db_column="id_entidad_emergencia")
    tipo = fk(TipoEntidadEmergencia, "id_tipo_entidad_emergencia")
    municipio = fk(Municipio, "id_municipio", nulo=True)
    nombre = models.CharField(max_length=150)
    telefono = models.CharField(max_length=20, blank=True, null=True)

    class Meta(ConAuditoria.Meta):
        db_table = tabla("entidad_emergencia")
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class RecorridoEntidadEmergencia(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "entidad_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "entidades_emergencia")
    entidad = fk(EntidadEmergencia, "id_entidad_emergencia")
    tiempo_traslado_minutos = models.SmallIntegerField(blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_entidad_emergencia")


class RecorridoAlistamiento(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "item_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "alistamiento")
    item = fk(ItemAlistamiento, "id_item_alistamiento")
    esta_cumplido = models.BooleanField(default=False)
    fecha_cumplimiento = models.DateField(blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_alistamiento")


# ---------- Instrumentos (formulario de portafolio y ficha técnica) ----------
class Instrumento(ModeloTurismo):
    id = models.AutoField(primary_key=True, db_column="id_instrumento")
    codigo = models.CharField(max_length=30)
    nombre = models.CharField(max_length=250)
    version = models.CharField(max_length=10)
    anio_vigencia = models.SmallIntegerField()

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("instrumento")
        ordering = ["codigo", "version"]

    def __str__(self):
        return f"{self.codigo} v{self.version}"


class Diligenciamiento(ConAuditoria):
    """Cada vez que un PST llena un instrumento (con elaboración, validación y declaración)."""

    id = models.AutoField(primary_key=True, db_column="id_diligenciamiento")
    instrumento = fk(Instrumento, "id_instrumento")
    prestador = fk(PrestadorTuristico, "id_prestador_turistico", related_name="diligenciamientos")
    recorrido = fk(Recorrido, "id_recorrido", nulo=True, related_name="diligenciamientos")
    estado = fk(EstadoDiligenciamiento, "id_estado_diligenciamiento")
    fecha_diligenciamiento = models.DateField(default=timezone.localdate)
    persona_elabora = fk(Persona, "id_persona_elabora", related_name="+")
    persona_valida = fk(Persona, "id_persona_valida", nulo=True, related_name="+")
    fecha_validacion = models.DateField(blank=True, null=True)
    acepta_declaracion_veracidad = models.BooleanField(default=False)
    persona_firmante = fk(Persona, "id_persona_firmante", nulo=True, related_name="+")
    fecha_declaracion = models.DateField(blank=True, null=True)

    class Meta(ConAuditoria.Meta):
        db_table = tabla("diligenciamiento")
        ordering = ["-fecha_diligenciamiento", "-id"]
