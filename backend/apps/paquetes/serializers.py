from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from apps.comun.mixins import PropietarioSerializerMixin
from apps.comun.permissions import es_admin
from apps.comun.serializers import ImagenBaseSerializer
from apps.comun.utils import enlace_whatsapp, url_absoluta
from apps.destinos.models import Destino
from apps.seguros.models import Seguro
from apps.seguros.serializers import SeguroResumenSerializer
from apps.servicios.models import Actividad, Hotel, TarifaHotel
from apps.servicios.serializers import ActividadResumenSerializer, HotelResumenSerializer, validar_uso_por_operador
from apps.usuarios.serializers import OperadorPublicoSerializer

from .models import ImagenPaquete, Paquete, PaqueteHotel, SalidaPaquete


def oferta_resumen(oferta):
    if oferta is None:
        return None
    return {"id": oferta.id, "titulo": oferta.titulo, "etiqueta": oferta.etiqueta, "fecha_fin": oferta.fecha_fin}


def imagen_principal_url(request, paquete):
    imagen = paquete.imagen_principal
    return url_absoluta(request, imagen.imagen, imagen.url_externa) if imagen else None


class ImagenPaqueteSerializer(ImagenBaseSerializer):
    class Meta(ImagenBaseSerializer.Meta):
        model = ImagenPaquete


class DestinoMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Destino
        fields = ["id", "nombre", "ciudad", "departamento"]


class SalidaSerializer(serializers.ModelSerializer):
    paquete_nombre = serializers.CharField(source="paquete.nombre", read_only=True)
    fecha_regreso = serializers.DateField(read_only=True)
    cupos_vendidos = serializers.IntegerField(read_only=True)
    reservable = serializers.BooleanField(read_only=True)

    class Meta:
        model = SalidaPaquete
        fields = [
            "id",
            "paquete",
            "paquete_nombre",
            "fecha_salida",
            "fecha_regreso",
            "cupos_totales",
            "cupos_disponibles",
            "cupos_vendidos",
            "activa",
            "reservable",
        ]
        read_only_fields = ["cupos_disponibles"]
        validators = []

    def validate_paquete(self, paquete):
        request = self.context.get("request")
        if (
            request
            and not es_admin(request.user)
            and paquete.operador != getattr(request.user, "perfil_operador", None)
        ):
            raise serializers.ValidationError("Solo puede programar salidas de sus propios paquetes.")
        if self.instance and paquete != self.instance.paquete:
            raise serializers.ValidationError("No se puede cambiar el paquete de una salida.")
        return paquete

    def validate(self, attrs):
        instancia = self.instance
        paquete = attrs.get("paquete", getattr(instancia, "paquete", None))
        fecha = attrs.get("fecha_salida", getattr(instancia, "fecha_salida", None))
        if "fecha_salida" in attrs and (instancia is None or attrs["fecha_salida"] != instancia.fecha_salida):
            if fecha <= timezone.localdate():
                raise serializers.ValidationError({"fecha_salida": "La fecha de salida debe ser posterior a hoy."})
            if instancia is not None and instancia.reservas.exists():
                raise serializers.ValidationError(
                    {"fecha_salida": "No se puede cambiar la fecha: la salida ya tiene reservas."}
                )
        if paquete and fecha:
            repetida = SalidaPaquete.objects.filter(paquete=paquete, fecha_salida=fecha).exclude(
                pk=getattr(instancia, "pk", None)
            )
            if repetida.exists():
                raise serializers.ValidationError(
                    {"fecha_salida": "Ya existe una salida de este paquete en esa fecha."}
                )
        if instancia is not None and "cupos_totales" in attrs and attrs["cupos_totales"] < instancia.cupos_vendidos:
            raise serializers.ValidationError(
                {"cupos_totales": f"Ya hay {instancia.cupos_vendidos} cupos vendidos; no puede ser menor."}
            )
        return attrs

    def create(self, validated_data):
        validated_data["cupos_disponibles"] = validated_data["cupos_totales"]
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if "cupos_totales" in validated_data:
            diferencia = validated_data["cupos_totales"] - instance.cupos_totales
            instance.cupos_disponibles += diferencia
        return super().update(instance, validated_data)


class PaqueteHotelSerializer(serializers.ModelSerializer):
    hotel = HotelResumenSerializer(read_only=True)
    tipo_habitacion_display = serializers.CharField(source="get_tipo_habitacion_display", read_only=True)

    class Meta:
        model = PaqueteHotel
        fields = ["hotel", "noches", "tipo_habitacion", "tipo_habitacion_display"]


class PaqueteHotelInputSerializer(serializers.Serializer):
    hotel = serializers.PrimaryKeyRelatedField(queryset=Hotel.objects.filter(activo=True))
    noches = serializers.IntegerField(min_value=1)
    tipo_habitacion = serializers.ChoiceField(choices=TarifaHotel.TIPOS_HABITACION, default=TarifaHotel.DOBLE)


class PaqueteListSerializer(serializers.ModelSerializer):
    destinos = DestinoMiniSerializer(many=True, read_only=True)
    operador_nombre = serializers.CharField(source="operador.razon_social", read_only=True)
    imagen = serializers.SerializerMethodField()
    descuento_persona = serializers.SerializerMethodField()
    precio_final = serializers.SerializerMethodField()
    oferta = serializers.SerializerMethodField()
    proxima_salida = serializers.SerializerMethodField()
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)

    class Meta:
        model = Paquete
        fields = [
            "id",
            "nombre",
            "slug",
            "descripcion_corta",
            "precio_persona",
            "descuento_persona",
            "precio_final",
            "oferta",
            "duracion_dias",
            "noches",
            "destinos",
            "operador",
            "operador_nombre",
            "imagen",
            "destacado",
            "estado",
            "estado_display",
            "proxima_salida",
        ]

    def get_imagen(self, obj):
        return imagen_principal_url(self.context.get("request"), obj)

    def get_descuento_persona(self, obj):
        return obj.descuento_persona()

    def get_precio_final(self, obj):
        return obj.precio_final()

    def get_oferta(self, obj):
        return oferta_resumen(obj.mejor_oferta())

    def get_proxima_salida(self, obj):
        salidas = [s for s in obj.salidas_futuras() if s.cupos_disponibles > 0]
        if not salidas:
            return None
        return {
            "id": salidas[0].id,
            "fecha_salida": salidas[0].fecha_salida,
            "cupos_disponibles": salidas[0].cupos_disponibles,
        }


class PaqueteDetailSerializer(PaqueteListSerializer):
    operador = OperadorPublicoSerializer(read_only=True)
    hoteles = PaqueteHotelSerializer(source="paquete_hoteles", many=True, read_only=True)
    actividades = ActividadResumenSerializer(many=True, read_only=True)
    seguros = SeguroResumenSerializer(many=True, read_only=True)
    imagenes = ImagenPaqueteSerializer(many=True, read_only=True)
    salidas = serializers.SerializerMethodField()
    itinerario = serializers.SerializerMethodField()
    whatsapp_url = serializers.SerializerMethodField()

    class Meta(PaqueteListSerializer.Meta):
        fields = PaqueteListSerializer.Meta.fields + [
            "descripcion",
            "personas_minimas",
            "incluye",
            "no_incluye",
            "recomendaciones",
            "hoteles",
            "actividades",
            "seguros",
            "imagenes",
            "salidas",
            "itinerario",
            "whatsapp_url",
            "creado",
            "actualizado",
        ]

    def get_salidas(self, obj):
        return SalidaSerializer(obj.salidas_futuras(), many=True, context=self.context).data

    def get_itinerario(self, obj):
        from apps.itinerarios.serializers import ItinerarioSerializer

        itinerario = getattr(obj, "itinerario", None)
        return ItinerarioSerializer(itinerario, context=self.context).data if itinerario else None

    def get_whatsapp_url(self, obj):
        mensaje = (
            f'Hola, me interesa el paquete "{obj.nombre}" que vi en SIGOT ({settings.FRONTEND_URL}/paquetes/{obj.id}).'
        )
        return enlace_whatsapp(obj.operador.whatsapp, mensaje)


class PaqueteWriteSerializer(PropietarioSerializerMixin, serializers.ModelSerializer):
    destinos = serializers.PrimaryKeyRelatedField(many=True, queryset=Destino.objects.filter(activo=True))
    actividades = serializers.PrimaryKeyRelatedField(
        many=True, required=False, queryset=Actividad.objects.filter(activo=True)
    )
    seguros = serializers.PrimaryKeyRelatedField(many=True, required=False, queryset=Seguro.objects.filter(activo=True))
    hoteles = PaqueteHotelInputSerializer(many=True, required=False)

    class Meta:
        model = Paquete
        fields = [
            "id",
            "operador",
            "nombre",
            "descripcion_corta",
            "descripcion",
            "precio_persona",
            "duracion_dias",
            "noches",
            "personas_minimas",
            "incluye",
            "no_incluye",
            "recomendaciones",
            "estado",
            "destacado",
            "destinos",
            "actividades",
            "seguros",
            "hoteles",
        ]
        extra_kwargs = {"operador": {"required": False}}

    def validate_destinos(self, destinos):
        if not destinos:
            raise serializers.ValidationError("Seleccione al menos un destino.")
        return destinos

    def validate_actividades(self, actividades):
        request = self.context.get("request")
        for actividad in actividades:
            validar_uso_por_operador(request, actividad, f"La actividad '{actividad}' pertenece a otro operador.")
        return actividades

    def validate_hoteles(self, hoteles):
        request = self.context.get("request")
        vistos = set()
        for item in hoteles:
            hotel = item["hotel"]
            validar_uso_por_operador(request, hotel, f"El hotel '{hotel.nombre}' pertenece a otro operador.")
            if hotel.pk in vistos:
                raise serializers.ValidationError(f"El hotel '{hotel.nombre}' está repetido.")
            vistos.add(hotel.pk)
        return hoteles

    def validate(self, attrs):
        attrs = super().validate(attrs)
        request = self.context.get("request")
        instancia = self.instance
        admin = request is not None and es_admin(request.user)
        if not admin:
            attrs.pop("destacado", None)
        if instancia is None and admin and not attrs.get("operador"):
            raise serializers.ValidationError({"operador": "Seleccione el operador turístico del paquete."})

        dias = attrs.get("duracion_dias", getattr(instancia, "duracion_dias", 1))
        noches = attrs.get("noches", getattr(instancia, "noches", 0))
        if noches > dias:
            raise serializers.ValidationError({"noches": "Las noches no pueden superar los días del paquete."})
        if "hoteles" in attrs:
            total_noches = sum(item["noches"] for item in attrs["hoteles"])
            if total_noches > noches:
                raise serializers.ValidationError(
                    {"hoteles": f"Las noches de hotel ({total_noches}) superan las noches del paquete ({noches})."}
                )

        estado = attrs.get("estado", getattr(instancia, "estado", Paquete.BORRADOR))
        if estado == Paquete.PUBLICADO:
            operador = attrs.get("operador") or getattr(instancia, "operador", None)
            if operador is None and request is not None:
                operador = getattr(request.user, "perfil_operador", None)
            if operador is not None and not operador.aprobado:
                raise serializers.ValidationError(
                    {
                        "estado": "La empresa aún no ha sido aprobada por el administrador; "
                        "guarde el paquete como borrador."
                    }
                )
        return attrs

    def _guardar_relaciones(self, paquete, relaciones):
        for campo in ("destinos", "actividades", "seguros"):
            if campo in relaciones:
                getattr(paquete, campo).set(relaciones[campo])
        if "hoteles" in relaciones:
            paquete.paquete_hoteles.all().delete()
            PaqueteHotel.objects.bulk_create(
                PaqueteHotel(paquete=paquete, orden=indice, **item) for indice, item in enumerate(relaciones["hoteles"])
            )

    @staticmethod
    def _separar_relaciones(datos):
        return {
            campo: datos.pop(campo) for campo in ("destinos", "actividades", "seguros", "hoteles") if campo in datos
        }

    @transaction.atomic
    def create(self, validated_data):
        relaciones = self._separar_relaciones(validated_data)
        paquete = Paquete.objects.create(**validated_data)
        self._guardar_relaciones(paquete, relaciones)
        return paquete

    @transaction.atomic
    def update(self, instance, validated_data):
        relaciones = self._separar_relaciones(validated_data)
        for campo, valor in validated_data.items():
            setattr(instance, campo, valor)
        instance.save()
        self._guardar_relaciones(instance, relaciones)
        return instance

    def to_representation(self, instance):
        return PaqueteDetailSerializer(instance, context=self.context).data
