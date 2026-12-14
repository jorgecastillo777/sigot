"""Secciones 2 y 3 del modelo: división territorial, personas y prestadores turísticos (PST)."""

from django.db import models

from .base import ConAuditoria, ModeloTurismo, fk, fk_padre, tabla
from .catalogos import ServicioComplementario, TipoCanalContacto, TipoFoto, TipoRespaldo


# ---------- División territorial ----------
class Departamento(ModeloTurismo):
    id = models.SmallAutoField(primary_key=True, db_column="id_departamento")
    codigo_dane = models.CharField(max_length=2, unique=True)
    nombre = models.CharField(max_length=80, unique=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("departamento")
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Municipio(ModeloTurismo):
    id = models.AutoField(primary_key=True, db_column="id_municipio")
    departamento = fk(Departamento, "id_departamento", related_name="municipios")
    codigo_dane = models.CharField(max_length=5, unique=True)
    nombre = models.CharField(max_length=80)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("municipio")
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Corregimiento(ModeloTurismo):
    id = models.AutoField(primary_key=True, db_column="id_corregimiento")
    municipio = fk(Municipio, "id_municipio", related_name="corregimientos")
    nombre = models.CharField(max_length=80)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("corregimiento")
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Vereda(ModeloTurismo):
    id = models.AutoField(primary_key=True, db_column="id_vereda")
    municipio = fk(Municipio, "id_municipio", related_name="veredas")
    corregimiento = fk(Corregimiento, "id_corregimiento", nulo=True, related_name="veredas")
    nombre = models.CharField(max_length=80)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("vereda")
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


# ---------- Personas y prestadores ----------
class Persona(ConAuditoria):
    id = models.AutoField(primary_key=True, db_column="id_persona")
    nombre_completo = models.CharField(max_length=150)
    numero_documento = models.CharField(max_length=20, unique=True, blank=True, null=True)

    class Meta(ConAuditoria.Meta):
        db_table = tabla("persona")
        ordering = ["nombre_completo"]

    def __str__(self):
        return self.nombre_completo


class PrestadorTuristico(ConAuditoria):
    id = models.AutoField(primary_key=True, db_column="id_prestador_turistico")
    numero_registro = models.CharField("RNT", max_length=30, unique=True, blank=True, null=True)
    nombre_comercial = models.CharField(max_length=150)
    representante = fk(Persona, "id_persona_representante", related_name="prestadores_representados")
    cargo_representante = models.CharField(max_length=100, blank=True, null=True)
    municipio = fk(Municipio, "id_municipio", related_name="prestadores")
    corregimiento = fk(Corregimiento, "id_corregimiento", nulo=True, related_name="prestadores")
    vereda = fk(Vereda, "id_vereda", nulo=True, related_name="prestadores")
    historia_emprendimiento = models.CharField(max_length=600, blank=True, null=True)
    propuesta_valor = models.TextField(blank=True, null=True)
    tiene_logo_alta_resolucion = models.BooleanField(default=False)
    colores_marca = models.CharField(max_length=200, blank=True, null=True)
    autoriza_uso_imagen = models.BooleanField(default=False)
    esta_activo = models.BooleanField(default=True)

    class Meta(ConAuditoria.Meta):
        db_table = tabla("prestador_turistico")
        ordering = ["nombre_comercial"]

    def __str__(self):
        return self.nombre_comercial


class CanalContacto(ModeloTurismo):
    id = models.AutoField(primary_key=True, db_column="id_canal_contacto")
    prestador = fk_padre(PrestadorTuristico, "id_prestador_turistico", "canales")
    tipo = fk(TipoCanalContacto, "id_tipo_canal_contacto")
    valor = models.CharField(max_length=200)
    es_principal = models.BooleanField(default=False)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("canal_contacto")
        ordering = ["prestador_id", "-es_principal"]


class PrestadorRespaldo(ModeloTurismo):
    """Respaldos legales del PST (RNT, cámara de comercio, aval...). Llave: prestador + tipo."""

    pk = models.CompositePrimaryKey("prestador_id", "tipo_id")
    prestador = fk_padre(PrestadorTuristico, "id_prestador_turistico", "respaldos")
    tipo = fk(TipoRespaldo, "id_tipo_respaldo")
    identificador = models.CharField(max_length=150)
    entidad_emisora = models.CharField(max_length=150, blank=True, null=True)
    fecha_vencimiento = models.DateField(blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("prestador_respaldo")


class OfertaComplementaria(ModeloTurismo):
    pk = models.CompositePrimaryKey("prestador_id", "servicio_id")
    prestador = fk_padre(PrestadorTuristico, "id_prestador_turistico", "ofertas")
    servicio = fk(ServicioComplementario, "id_servicio_complementario")
    detalle = models.CharField(max_length=250, blank=True, null=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("oferta_complementaria")


class BancoFotografico(ModeloTurismo):
    pk = models.CompositePrimaryKey("prestador_id", "tipo_foto_id")
    prestador = fk_padre(PrestadorTuristico, "id_prestador_turistico", "fotos")
    tipo_foto = fk(TipoFoto, "id_tipo_foto")
    cantidad_fotos = models.PositiveSmallIntegerField(default=0)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("banco_fotografico")
