from django.contrib import admin

from .models import Capacitacion, Participante


class ParticipanteInline(admin.TabularInline):
    model = Participante
    extra = 0


@admin.register(Capacitacion)
class CapacitacionAdmin(admin.ModelAdmin):
    list_display = ["titulo", "fecha", "modalidad", "dirigida_a", "cupo", "estado"]
    list_filter = ["estado", "modalidad", "dirigida_a"]
    inlines = [ParticipanteInline]
