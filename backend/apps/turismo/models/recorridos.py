"""Secciones 4 y 5 del modelo: el recorrido, sus fichas 1:1, sus partes y sus relaciones N:M."""

from django.db import models
from django.utils import timezone

from .base import ConAuditoria, ModeloTurismo, fk, fk_padre, tabla
from .catalogos import (
    EjeTematico,
    Equipamiento,
    EstadoRecorrido,
    ModalidadRecorrido,
    NivelDificultad,
    PerfilTalentoHumano,
    PublicoObjetivo,
    ServicioIncluido,
    Temporada,
    TipoAccesoVial,
    TipoEstacion,
    TipoTarifa,
)
from .prestadores import PrestadorTuristico


class Recorrido(ConAuditoria):
    id = models.AutoField(primary_key=True, db_column="id_recorrido")
    nombre_comercial = models.CharField(max_length=150)
    eslogan = models.CharField(max_length=250, blank=True, null=True)
    modalidad = fk(ModalidadRecorrido, "id_modalidad_recorrido")
    estado = fk(EstadoRecorrido, "id_estado_recorrido")
    prestador_lider = fk(PrestadorTuristico, "id_prestador_lider", related_name="recorridos_liderados")
    descripcion_experiencia = models.TextField(blank=True, null=True)
    relato_central = models.TextField(blank=True, null=True)

    class Meta(ConAuditoria.Meta):
        db_table = tabla("recorrido")
        ordering = ["nombre_comercial"]

    def __str__(self):
        return self.nombre_comercial


# ---------- Fichas 1:1 (la llave primaria es el mismo id_recorrido) ----------
class RecorridoUbicacion(ModeloTurismo):
    recorrido = models.OneToOneField(
        Recorrido, models.DO_NOTHING, primary_key=True, db_column="id_recorrido", related_name="ubicacion"
    )
    ecosistema_sector = models.CharField(max_length=100, default="Madrevieja Videles")
    punto_encuentro = models.CharField(max_length=250, blank=True, null=True)
    punto_inicio = models.CharField(max_length=200, blank=True, null=True)
    punto_finalizacion = models.CharField(max_length=200, blank=True, null=True)
    latitud_inicio = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitud_inicio = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_ubicacion")


class RecorridoCaracterizacion(ModeloTurismo):
    recorrido = models.OneToOneField(
        Recorrido, models.DO_NOTHING, primary_key=True, db_column="id_recorrido", related_name="caracterizacion"
    )
    duracion_minutos = models.IntegerField(blank=True, null=True)
    distancia_km = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    altitud_minima_msnm = models.IntegerField(blank=True, null=True)
    altitud_maxima_msnm = models.IntegerField(blank=True, null=True)
    desnivel_m = models.IntegerField(blank=True, null=True)
    nivel_dificultad = fk(NivelDificultad, "id_nivel_dificultad", nulo=True)
    cantidad_minima_visitantes = models.SmallIntegerField(blank=True, null=True)
    cantidad_maxima_visitantes = models.SmallIntegerField(blank=True, null=True)
    visitantes_por_guia = models.SmallIntegerField(blank=True, null=True)
    hora_inicio_recomendada = models.TimeField(blank=True, null=True)
    hora_fin_recomendada = models.TimeField(blank=True, null=True)
    edad_minima_anios = models.SmallIntegerField(blank=True, null=True)
    restricciones_medicas = models.TextField(blank=True, null=True)
    accesibilidad_universal = models.TextField(blank=True, null=True)
    indumentaria_obligatoria = models.TextField(blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_caracterizacion")


class RecorridoCondicionComercial(ModeloTurismo):
    recorrido = models.OneToOneField(
        Recorrido, models.DO_NOTHING, primary_key=True, db_column="id_recorrido", related_name="condicion_comercial"
    )
    servicios_no_incluidos = models.TextField(blank=True, null=True)
    recomendaciones_visitante = models.TextField(blank=True, null=True)
    porcentaje_anticipo = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    dias_anticipacion_reserva = models.SmallIntegerField(blank=True, null=True)
    permite_reprogramacion_clima = models.BooleanField(default=False)
    porcentaje_comision_aliados = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    politica_reserva_cancelacion = models.TextField(blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_condicion_comercial")


# ---------- Partes del recorrido con id propio ----------
class ArticulacionPotencial(ModeloTurismo):
    id = models.AutoField(primary_key=True, db_column="id_articulacion_potencial")
    recorrido = fk_padre(Recorrido, "id_recorrido", "articulaciones")
    prestador = fk(PrestadorTuristico, "id_prestador_turistico", nulo=True)
    descripcion = models.CharField(max_length=300, blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("articulacion_potencial")
        ordering = ["id"]


class MomentoDestacado(ModeloTurismo):
    id = models.AutoField(primary_key=True, db_column="id_momento_destacado")
    recorrido = fk_padre(Recorrido, "id_recorrido", "momentos")
    numero_orden = models.SmallIntegerField()
    descripcion = models.CharField(max_length=300)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("momento_destacado")
        ordering = ["recorrido_id", "numero_orden"]


class Estacion(ModeloTurismo):
    """Estación del guion interpretativo (0 = bienvenida)."""

    id = models.AutoField(primary_key=True, db_column="id_estacion")
    recorrido = fk_padre(Recorrido, "id_recorrido", "estaciones")
    tipo = fk(TipoEstacion, "id_tipo_estacion")
    numero_orden = models.SmallIntegerField()
    nombre = models.CharField(max_length=150)
    minuto_inicio = models.SmallIntegerField(blank=True, null=True)
    minuto_fin = models.SmallIntegerField(blank=True, null=True)
    sector_lugar = models.CharField(max_length=150, blank=True, null=True)
    recurso_focal = models.CharField(max_length=300, blank=True, null=True)
    tema_guion = models.TextField(blank=True, null=True)
    tecnica_interpretativa = models.TextField(blank=True, null=True)
    apoyo_didactico = models.CharField(max_length=250, blank=True, null=True)
    prestador_responsable = fk(PrestadorTuristico, "id_prestador_responsable", nulo=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("estacion")
        ordering = ["recorrido_id", "numero_orden"]


class Tarifa(ModeloTurismo):
    """Precio por rango de visitantes (visitantes_hasta vacío = sin tope)."""

    id = models.AutoField(primary_key=True, db_column="id_tarifa")
    recorrido = fk_padre(Recorrido, "id_recorrido", "tarifas")
    tipo = fk(TipoTarifa, "id_tipo_tarifa")
    visitantes_desde = models.SmallIntegerField(blank=True, null=True)
    visitantes_hasta = models.SmallIntegerField(blank=True, null=True)
    valor_cop = models.DecimalField(max_digits=12, decimal_places=2)
    fecha_vigencia_desde = models.DateField(default=timezone.localdate)
    fecha_vigencia_hasta = models.DateField(blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("tarifa")
        ordering = ["recorrido_id", "tipo_id", "visitantes_desde"]


# ---------- Relaciones N:M (llave compuesta: recorrido + elemento) ----------
class RecorridoPrestadorAliado(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "prestador_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "aliados")
    prestador = fk(PrestadorTuristico, "id_prestador_turistico", related_name="recorridos_aliados")
    rol_servicio = models.CharField(max_length=200, blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_prestador_aliado")


class RecorridoEjeTematico(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "eje_tematico_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "ejes_tematicos")
    eje_tematico = fk(EjeTematico, "id_eje_tematico")
    detalle = models.CharField(max_length=150, blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_eje_tematico")


class RecorridoTipoAccesoVial(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "tipo_acceso_vial_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "accesos_viales")
    tipo_acceso_vial = fk(TipoAccesoVial, "id_tipo_acceso_vial")

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_tipo_acceso_vial")


class RecorridoTemporada(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "temporada_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "temporadas")
    temporada = fk(Temporada, "id_temporada")

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_temporada")


class RecorridoPublicoObjetivo(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "publico_objetivo_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "publicos_objetivo")
    publico_objetivo = fk(PublicoObjetivo, "id_publico_objetivo")

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_publico_objetivo")


class RecorridoServicioIncluido(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "servicio_incluido_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "servicios_incluidos")
    servicio_incluido = fk(ServicioIncluido, "id_servicio_incluido")
    detalle = models.CharField(max_length=250, blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_servicio_incluido")


class RecorridoPerfilTalento(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "perfil_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "talento_humano")
    perfil = fk(PerfilTalentoHumano, "id_perfil_talento_humano")
    cantidad_personas = models.SmallIntegerField(default=1)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_perfil_talento")


class RecorridoEquipamiento(ModeloTurismo):
    pk = models.CompositePrimaryKey("recorrido_id", "equipamiento_id")
    recorrido = fk_padre(Recorrido, "id_recorrido", "equipamiento")
    equipamiento = fk(Equipamiento, "id_equipamiento")
    detalle = models.CharField(max_length=200, blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("recorrido_equipamiento")
