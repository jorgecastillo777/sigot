"""Sección 1 del modelo: 24 catálogos (listas de valores administrables)."""

from django.db import models

from .base import Catalogo, ModeloTurismo, fk, tabla


def _pk(columna):
    return models.SmallAutoField(primary_key=True, db_column=columna)


# --- Prestador (formulario de portafolio) ---
class TipoCanalContacto(Catalogo):
    id = _pk("id_tipo_canal_contacto")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_tipo_canal_contacto")


class TipoRespaldo(Catalogo):
    id = _pk("id_tipo_respaldo")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_tipo_respaldo")


class ServicioComplementario(Catalogo):
    id = _pk("id_servicio_complementario")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_servicio_complementario")


class TipoFoto(Catalogo):
    id = _pk("id_tipo_foto")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_tipo_foto")


class EstadoDiligenciamiento(Catalogo):
    id = _pk("id_estado_diligenciamiento")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_estado_diligenciamiento")


# --- Recorrido (ficha técnica) ---
class ModalidadRecorrido(Catalogo):
    id = _pk("id_modalidad_recorrido")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_modalidad_recorrido")


class EstadoRecorrido(Catalogo):
    id = _pk("id_estado_recorrido")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_estado_recorrido")


class EjeTematico(Catalogo):
    id = _pk("id_eje_tematico")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_eje_tematico")


class TipoAccesoVial(Catalogo):
    id = _pk("id_tipo_acceso_vial")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_tipo_acceso_vial")


class NivelDificultad(Catalogo):
    id = _pk("id_nivel_dificultad")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_nivel_dificultad")


class Temporada(Catalogo):
    id = _pk("id_temporada")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_temporada")


class PublicoObjetivo(Catalogo):
    id = _pk("id_publico_objetivo")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_publico_objetivo")


class ServicioIncluido(Catalogo):
    id = _pk("id_servicio_incluido")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_servicio_incluido")


class PerfilTalentoHumano(Catalogo):
    id = _pk("id_perfil_talento_humano")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_perfil_talento_humano")


class Equipamiento(Catalogo):
    id = _pk("id_equipamiento")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_equipamiento")


class TipoEstacion(Catalogo):
    id = _pk("id_tipo_estacion")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_tipo_estacion")


class TipoTarifa(Catalogo):
    id = _pk("id_tipo_tarifa")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_tipo_tarifa")


# --- Riesgo, legalidad y sostenibilidad ---
class CategoriaRiesgo(Catalogo):
    id = _pk("id_categoria_riesgo")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_categoria_riesgo")


class NivelRiesgo(Catalogo):
    id = _pk("id_nivel_riesgo")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_nivel_riesgo")


class Riesgo(ModeloTurismo):
    """Catálogo de riesgos con medidas y protocolos sugeridos."""

    id = _pk("id_riesgo")
    categoria = fk(CategoriaRiesgo, "id_categoria_riesgo", related_name="riesgos")
    codigo = models.CharField(max_length=40, unique=True)
    nombre = models.CharField(max_length=150)
    medida_preventiva_sugerida = models.TextField(blank=True, null=True)
    protocolo_reaccion_sugerido = models.TextField(blank=True, null=True)
    esta_activo = models.BooleanField(default=True)

    class Meta(ModeloTurismo.Meta):
        db_table = tabla("cat_riesgo")
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class RequisitoLegal(Catalogo):
    id = _pk("id_requisito_legal")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_requisito_legal")


class CriterioSostenibilidad(Catalogo):
    id = _pk("id_criterio_sostenibilidad")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_criterio_sostenibilidad")


class ItemAlistamiento(Catalogo):
    id = _pk("id_item_alistamiento")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_item_alistamiento")


class TipoEntidadEmergencia(Catalogo):
    id = _pk("id_tipo_entidad_emergencia")

    class Meta(Catalogo.Meta):
        db_table = tabla("cat_tipo_entidad_emergencia")


# Ruta de la API (/api/catalogos/<ruta>/) de cada catálogo, en el orden del modelo.
CATALOGOS = {
    "tipos-canal-contacto": TipoCanalContacto,
    "tipos-respaldo": TipoRespaldo,
    "servicios-complementarios": ServicioComplementario,
    "tipos-foto": TipoFoto,
    "estados-diligenciamiento": EstadoDiligenciamiento,
    "modalidades-recorrido": ModalidadRecorrido,
    "estados-recorrido": EstadoRecorrido,
    "ejes-tematicos": EjeTematico,
    "tipos-acceso-vial": TipoAccesoVial,
    "niveles-dificultad": NivelDificultad,
    "temporadas": Temporada,
    "publicos-objetivo": PublicoObjetivo,
    "servicios-incluidos": ServicioIncluido,
    "perfiles-talento-humano": PerfilTalentoHumano,
    "equipamientos": Equipamiento,
    "tipos-estacion": TipoEstacion,
    "categorias-riesgo": CategoriaRiesgo,
    "niveles-riesgo": NivelRiesgo,
    "riesgos": Riesgo,
    "requisitos-legales": RequisitoLegal,
    "criterios-sostenibilidad": CriterioSostenibilidad,
    "items-alistamiento": ItemAlistamiento,
    "tipos-tarifa": TipoTarifa,
    "tipos-entidad-emergencia": TipoEntidadEmergencia,
}
