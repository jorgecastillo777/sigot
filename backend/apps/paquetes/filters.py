from django.utils import timezone
from django_filters import rest_framework as filtros

from .models import Paquete


class PaqueteFilter(filtros.FilterSet):
    destino = filtros.NumberFilter(field_name="destinos__id", distinct=True)
    categoria = filtros.NumberFilter(field_name="destinos__categoria__id", distinct=True)
    departamento = filtros.CharFilter(field_name="destinos__departamento", lookup_expr="iexact", distinct=True)
    precio_min = filtros.NumberFilter(field_name="precio_persona", lookup_expr="gte")
    precio_max = filtros.NumberFilter(field_name="precio_persona", lookup_expr="lte")
    duracion_min = filtros.NumberFilter(field_name="duracion_dias", lookup_expr="gte")
    duracion_max = filtros.NumberFilter(field_name="duracion_dias", lookup_expr="lte")
    fecha_desde = filtros.DateFilter(method="filtrar_fecha", label="Con salidas disponibles desde esta fecha")
    con_oferta = filtros.BooleanFilter(method="filtrar_oferta")
    operador = filtros.NumberFilter(field_name="operador__id")

    class Meta:
        model = Paquete
        fields = ["destino", "categoria", "departamento", "estado", "destacado", "operador"]

    def filtrar_fecha(self, consulta, nombre, valor):
        return consulta.filter(
            salidas__activa=True, salidas__fecha_salida__gte=valor, salidas__cupos_disponibles__gt=0
        ).distinct()

    def filtrar_oferta(self, consulta, nombre, valor):
        hoy = timezone.localdate()
        filtro = {
            "ofertas__activa": True,
            "ofertas__fecha_inicio__lte": hoy,
            "ofertas__fecha_fin__gte": hoy,
        }
        return consulta.filter(**filtro).distinct() if valor else consulta.exclude(**filtro)
