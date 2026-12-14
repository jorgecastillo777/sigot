from django.conf import settings
from django.utils import timezone
from rest_framework import serializers

from apps.comun.permissions import es_admin, operador_de
from apps.comun.utils import enlace_whatsapp, url_absoluta
from apps.comun.validators import validar_documento, validar_telefono
from apps.paquetes.models import Paquete, SalidaPaquete
from apps.seguros.models import Seguro
from apps.usuarios.models import TIPOS_DOCUMENTO, Usuario
from apps.usuarios.serializers import UsuarioResumenSerializer

from .models import Cotizacion, HistorialEstadoReserva, Reserva, SeguroViajero, Viajero


def acciones_permitidas(reserva, usuario):
    """Estados a los que el usuario puede llevar la reserva (para mostrar solo botones válidos)."""
    if usuario is None or not usuario.is_authenticated:
        return []
    paquete = reserva.salida.paquete
    gestor = es_admin(usuario) or (
        usuario.tiene_permiso("reservas.gestionar") and paquete.operador == operador_de(usuario)
    )
    if gestor:
        acciones = set(Reserva.TRANSICIONES[reserva.estado])
        if reserva.salida.fecha_salida > timezone.localdate():
            acciones.discard(Reserva.COMPLETADA)
        orden = [estado for estado, _ in Reserva.ESTADOS]
        return sorted(acciones, key=orden.index)
    if reserva.cliente_id == usuario.id and reserva.estado in (Reserva.PENDIENTE, Reserva.CONFIRMADA):
        return [Reserva.CANCELADA]
    return []


class ViajeroEntradaSerializer(serializers.Serializer):
    nombres = serializers.CharField(max_length=100)
    apellidos = serializers.CharField(max_length=100)
    tipo_documento = serializers.ChoiceField(choices=TIPOS_DOCUMENTO, default="CC")
    numero_documento = serializers.CharField(max_length=20, validators=[validar_documento])
    fecha_nacimiento = serializers.DateField(required=False, allow_null=True)
    telefono = serializers.CharField(max_length=20, required=False, allow_blank=True, validators=[validar_telefono])
    email = serializers.EmailField(required=False, allow_blank=True)
    es_titular = serializers.BooleanField(default=False)
    seguros = serializers.PrimaryKeyRelatedField(many=True, required=False, queryset=Seguro.objects.all())

    def validate_fecha_nacimiento(self, valor):
        if valor and valor > timezone.localdate():
            raise serializers.ValidationError("La fecha de nacimiento no puede ser futura.")
        return valor


class ReservaCrearSerializer(serializers.Serializer):
    salida = serializers.PrimaryKeyRelatedField(queryset=SalidaPaquete.objects.select_related("paquete__operador"))
    tipo = serializers.ChoiceField(choices=Reserva.TIPOS, default=Reserva.INDIVIDUAL)
    num_personas = serializers.IntegerField(min_value=1, max_value=200)
    nombre_grupo = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")
    observaciones = serializers.CharField(required=False, allow_blank=True, default="")
    cliente = serializers.PrimaryKeyRelatedField(
        queryset=Usuario.objects.filter(is_active=True),
        required=False,
        help_text="Solo para operadores y administradores que registran la reserva de un cliente.",
    )
    viajeros = ViajeroEntradaSerializer(many=True)

    def validate_viajeros(self, viajeros):
        if not viajeros:
            raise serializers.ValidationError("Registre al menos un viajero.")
        documentos = [(v["tipo_documento"], v["numero_documento"]) for v in viajeros]
        if len(documentos) != len(set(documentos)):
            raise serializers.ValidationError("Hay viajeros con el mismo documento.")
        if sum(1 for v in viajeros if v.get("es_titular")) > 1:
            raise serializers.ValidationError("Solo puede haber un viajero titular.")
        return viajeros


class CalcularReservaSerializer(serializers.Serializer):
    paquete = serializers.PrimaryKeyRelatedField(queryset=Paquete.objects.all(), required=False)
    salida = serializers.PrimaryKeyRelatedField(queryset=SalidaPaquete.objects.all(), required=False)
    num_personas = serializers.IntegerField(min_value=1, max_value=200)
    seguros_por_viajero = serializers.ListField(
        child=serializers.ListField(child=serializers.IntegerField(), allow_empty=True),
        required=False,
        help_text="Lista con los IDs de seguros de cada viajero, ej. [[1], [], [1, 2]].",
    )

    def validate(self, attrs):
        if not attrs.get("paquete") and not attrs.get("salida"):
            raise serializers.ValidationError("Indique el paquete o la salida.")
        attrs["paquete"] = attrs["salida"].paquete if attrs.get("salida") else attrs["paquete"]
        ids = {i for lista in attrs.get("seguros_por_viajero", []) for i in lista}
        seguros = Seguro.objects.filter(activo=True).in_bulk(ids)
        if len(seguros) != len(ids):
            raise serializers.ValidationError({"seguros_por_viajero": "Hay seguros inexistentes o inactivos."})
        attrs["seguros_objetos"] = [[seguros[i] for i in lista] for lista in attrs.get("seguros_por_viajero", [])]
        return attrs


class CambiarEstadoSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=Reserva.ESTADOS)
    comentario = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")


class SeguroAplicadoSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="seguro.id", read_only=True)
    nombre = serializers.CharField(source="seguro.nombre", read_only=True)
    aseguradora = serializers.CharField(source="seguro.aseguradora", read_only=True)

    class Meta:
        model = SeguroViajero
        fields = ["id", "nombre", "aseguradora", "costo_aplicado"]


class ViajeroSerializer(serializers.ModelSerializer):
    seguros = SeguroAplicadoSerializer(source="seguros_aplicados", many=True, read_only=True)
    tipo_documento_display = serializers.CharField(source="get_tipo_documento_display", read_only=True)

    class Meta:
        model = Viajero
        fields = [
            "id",
            "nombres",
            "apellidos",
            "tipo_documento",
            "tipo_documento_display",
            "numero_documento",
            "fecha_nacimiento",
            "telefono",
            "email",
            "es_titular",
            "seguros",
        ]


class HistorialSerializer(serializers.ModelSerializer):
    usuario = serializers.CharField(source="usuario.nombre_completo", read_only=True, default="Sistema")
    estado_nuevo_display = serializers.CharField(source="get_estado_nuevo_display", read_only=True)

    class Meta:
        model = HistorialEstadoReserva
        fields = ["estado_anterior", "estado_nuevo", "estado_nuevo_display", "usuario", "comentario", "fecha"]


class ReservaListSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source="cliente.nombre_completo", read_only=True)
    paquete_id = serializers.IntegerField(source="salida.paquete_id", read_only=True)
    paquete_nombre = serializers.CharField(source="salida.paquete.nombre", read_only=True)
    fecha_salida = serializers.DateField(source="salida.fecha_salida", read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)
    tipo_display = serializers.CharField(source="get_tipo_display", read_only=True)
    puede_pagarse = serializers.BooleanField(read_only=True)

    class Meta:
        model = Reserva
        fields = [
            "id",
            "codigo",
            "cliente",
            "cliente_nombre",
            "paquete_id",
            "paquete_nombre",
            "fecha_salida",
            "tipo",
            "tipo_display",
            "nombre_grupo",
            "num_personas",
            "total",
            "estado",
            "estado_display",
            "puede_pagarse",
            "creado",
        ]


class ReservaSerializer(ReservaListSerializer):
    cliente = UsuarioResumenSerializer(read_only=True)
    paquete = serializers.SerializerMethodField()
    salida = serializers.SerializerMethodField()
    viajeros = ViajeroSerializer(many=True, read_only=True)
    historial = HistorialSerializer(many=True, read_only=True)
    pagos = serializers.SerializerMethodField()
    oferta_titulo = serializers.CharField(source="oferta.titulo", read_only=True, default=None)
    acciones = serializers.SerializerMethodField()

    class Meta(ReservaListSerializer.Meta):
        fields = ReservaListSerializer.Meta.fields + [
            "paquete",
            "salida",
            "precio_persona",
            "subtotal",
            "descuento",
            "oferta_titulo",
            "total_seguros",
            "observaciones",
            "viajeros",
            "historial",
            "pagos",
            "acciones",
            "actualizado",
        ]

    def get_paquete(self, obj):
        paquete = obj.salida.paquete
        imagen = paquete.imagen_principal
        mensaje = f'Hola, tengo una consulta sobre mi reserva {obj.codigo} del paquete "{paquete.nombre}".'
        return {
            "id": paquete.id,
            "nombre": paquete.nombre,
            "duracion_dias": paquete.duracion_dias,
            "imagen": url_absoluta(self.context.get("request"), imagen.imagen, imagen.url_externa) if imagen else None,
            "operador": paquete.operador.razon_social,
            "whatsapp_url": enlace_whatsapp(paquete.operador.whatsapp, mensaje),
        }

    def get_salida(self, obj):
        return {"id": obj.salida.id, "fecha_salida": obj.salida.fecha_salida, "fecha_regreso": obj.salida.fecha_regreso}

    def get_pagos(self, obj):
        return [
            {
                "id": pago.id,
                "referencia": pago.referencia,
                "estado": pago.estado,
                "estado_display": pago.get_estado_display(),
                "monto": pago.monto,
                "proveedor": pago.proveedor,
                "metodo_pago": pago.metodo_pago,
                "creado": pago.creado,
            }
            for pago in obj.pagos.all()
        ]

    def get_acciones(self, obj):
        request = self.context.get("request")
        return acciones_permitidas(obj, request.user if request else None)


class CotizacionSerializer(serializers.ModelSerializer):
    operador_nombre = serializers.CharField(source="operador.razon_social", read_only=True)
    paquete_nombre = serializers.CharField(source="paquete.nombre", read_only=True)
    fecha_salida = serializers.DateField(source="salida.fecha_salida", read_only=True, default=None)
    seguro_nombre = serializers.CharField(source="seguro.nombre", read_only=True, default=None)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)
    reserva_codigo = serializers.CharField(source="reserva.codigo", read_only=True, default=None)
    vigencia_hasta = serializers.DateField(required=False, allow_null=True)

    class Meta:
        model = Cotizacion
        fields = [
            "id",
            "codigo",
            "operador",
            "operador_nombre",
            "paquete",
            "paquete_nombre",
            "salida",
            "fecha_salida",
            "nombre_cliente",
            "email_cliente",
            "telefono_cliente",
            "num_personas",
            "seguro",
            "seguro_nombre",
            "precio_persona",
            "subtotal",
            "descuento",
            "total_seguros",
            "total",
            "vigencia_hasta",
            "estado",
            "estado_display",
            "observaciones",
            "reserva",
            "reserva_codigo",
            "creado",
        ]
        read_only_fields = [
            "codigo",
            "operador",
            "precio_persona",
            "subtotal",
            "descuento",
            "total_seguros",
            "total",
            "estado",
            "reserva",
        ]

    def validate_paquete(self, paquete):
        request = self.context.get("request")
        if request and not es_admin(request.user) and paquete.operador != operador_de(request.user):
            raise serializers.ValidationError("Solo puede cotizar sus propios paquetes.")
        if paquete.estado == Paquete.INACTIVO:
            raise serializers.ValidationError("El paquete está inactivo.")
        return paquete

    def validate_seguro(self, seguro):
        if seguro and not seguro.activo:
            raise serializers.ValidationError("El seguro no está disponible.")
        return seguro

    def validate(self, attrs):
        if self.instance and self.instance.estado == Cotizacion.CONVERTIDA:
            raise serializers.ValidationError("La cotización ya fue convertida en reserva y no puede modificarse.")
        paquete = attrs.get("paquete", getattr(self.instance, "paquete", None))
        salida = attrs.get("salida", getattr(self.instance, "salida", None))
        if salida and salida.paquete_id != paquete.id:
            raise serializers.ValidationError({"salida": "La salida no corresponde al paquete seleccionado."})
        if "vigencia_hasta" in attrs and attrs["vigencia_hasta"] is None:
            attrs.pop("vigencia_hasta")  # vacío = por defecto al crear, sin cambios al editar
        vigencia = attrs.get("vigencia_hasta")
        if vigencia and vigencia < timezone.localdate():
            raise serializers.ValidationError({"vigencia_hasta": "La vigencia no puede estar en el pasado."})
        return attrs


class ConvertirCotizacionSerializer(serializers.Serializer):
    salida = serializers.PrimaryKeyRelatedField(queryset=SalidaPaquete.objects.all(), required=False)
    nombre_grupo = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")
    viajeros = ViajeroEntradaSerializer(many=True)

    def validate_viajeros(self, viajeros):
        return ReservaCrearSerializer().validate_viajeros(viajeros)


def vigencia_por_defecto():
    from datetime import timedelta

    return timezone.localdate() + timedelta(days=settings.SIGOT["DIAS_VIGENCIA_COTIZACION"])
