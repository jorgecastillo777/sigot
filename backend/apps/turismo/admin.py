"""Panel /admin/ para administrar catálogos y registros principales.
(Las tablas de llave compuesta se gestionan por la API: el admin de Django aún no las soporta.)"""

from django.contrib import admin

from . import models as m

for modelo in m.CATALOGOS.values():
    admin.site.register(
        modelo,
        list_display=["codigo", "nombre", "esta_activo"],
        list_filter=["esta_activo"],
        search_fields=["codigo", "nombre"],
    )


@admin.register(m.Departamento, m.Municipio, m.Corregimiento, m.Vereda)
class TerritorioAdmin(admin.ModelAdmin):
    search_fields = ["nombre"]


@admin.register(m.Persona)
class PersonaAdmin(admin.ModelAdmin):
    list_display = ["nombre_completo", "numero_documento"]
    search_fields = ["nombre_completo", "numero_documento"]


class CanalInline(admin.TabularInline):
    model = m.CanalContacto
    extra = 0


@admin.register(m.PrestadorTuristico)
class PrestadorAdmin(admin.ModelAdmin):
    list_display = ["nombre_comercial", "numero_registro", "municipio", "esta_activo"]
    list_filter = ["esta_activo", "municipio"]
    search_fields = ["nombre_comercial", "numero_registro"]
    inlines = [CanalInline]


class EstacionInline(admin.TabularInline):
    model = m.Estacion
    extra = 0
    fk_name = "recorrido"
    fields = ["numero_orden", "tipo", "nombre", "minuto_inicio", "minuto_fin"]


class TarifaInline(admin.TabularInline):
    model = m.Tarifa
    extra = 0


class MomentoInline(admin.TabularInline):
    model = m.MomentoDestacado
    extra = 0
    max_num = 3


@admin.register(m.Recorrido)
class RecorridoAdmin(admin.ModelAdmin):
    list_display = ["nombre_comercial", "prestador_lider", "modalidad", "estado"]
    list_filter = ["estado", "modalidad"]
    search_fields = ["nombre_comercial"]
    inlines = [MomentoInline, EstacionInline, TarifaInline]


@admin.register(m.EntidadEmergencia)
class EntidadEmergenciaAdmin(admin.ModelAdmin):
    list_display = ["nombre", "tipo", "telefono"]


@admin.register(m.Instrumento)
class InstrumentoAdmin(admin.ModelAdmin):
    list_display = ["codigo", "nombre", "version", "anio_vigencia"]


@admin.register(m.Diligenciamiento)
class DiligenciamientoAdmin(admin.ModelAdmin):
    list_display = ["instrumento", "prestador", "recorrido", "estado", "fecha_diligenciamiento"]
    list_filter = ["estado", "instrumento"]
