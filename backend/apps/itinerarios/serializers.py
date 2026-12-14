from django.db import transaction
from rest_framework import serializers

from apps.destinos.models import Destino
from apps.servicios.models import Actividad, Hotel

from .models import Itinerario, ItinerarioDia, ItinerarioItem


def minutos(hora):
    return hora.hour * 60 + hora.minute


class ItinerarioItemSerializer(serializers.ModelSerializer):
    hora_fin = serializers.TimeField(read_only=True)
    actividad = serializers.PrimaryKeyRelatedField(queryset=Actividad.objects.all(), required=False, allow_null=True)
    destino = serializers.PrimaryKeyRelatedField(queryset=Destino.objects.all(), required=False, allow_null=True)
    actividad_nombre = serializers.CharField(source="actividad.nombre", read_only=True, default=None)
    destino_nombre = serializers.CharField(source="destino.nombre", read_only=True, default=None)

    class Meta:
        model = ItinerarioItem
        fields = [
            "id",
            "hora_inicio",
            "hora_fin",
            "duracion_minutos",
            "titulo",
            "descripcion",
            "actividad",
            "actividad_nombre",
            "destino",
            "destino_nombre",
            "lugar",
        ]


class ItinerarioDiaSerializer(serializers.ModelSerializer):
    hotel = serializers.PrimaryKeyRelatedField(queryset=Hotel.objects.all(), required=False, allow_null=True)
    hotel_nombre = serializers.CharField(source="hotel.nombre", read_only=True, default=None)
    items = ItinerarioItemSerializer(many=True, required=False)

    class Meta:
        model = ItinerarioDia
        fields = ["id", "numero_dia", "titulo", "descripcion", "hotel", "hotel_nombre", "items"]
        validators = []


class ItinerarioSerializer(serializers.ModelSerializer):
    """
    El itinerario se guarda completo en una sola operación (PUT): días con sus actividades.
    Valida coherencia con el paquete: días dentro de la duración, hoteles, actividades y
    destinos asociados al paquete, y que las actividades de un mismo día no se crucen.
    """

    dias = ItinerarioDiaSerializer(many=True)

    class Meta:
        model = Itinerario
        fields = ["id", "paquete", "descripcion_general", "dias", "actualizado"]
        read_only_fields = ["paquete", "actualizado"]

    def validate_dias(self, dias):
        paquete = self.context["paquete"]
        hoteles = set(paquete.hoteles.values_list("id", flat=True))
        actividades = set(paquete.actividades.values_list("id", flat=True))
        destinos = set(paquete.destinos.values_list("id", flat=True))
        numeros = set()
        for dia in dias:
            numero = dia["numero_dia"]
            if numero > paquete.duracion_dias:
                raise serializers.ValidationError(
                    f"El paquete dura {paquete.duracion_dias} días; no existe el día {numero}."
                )
            if numero in numeros:
                raise serializers.ValidationError(f"El día {numero} está repetido.")
            numeros.add(numero)
            hotel = dia.get("hotel")
            if hotel and hotel.id not in hoteles:
                raise serializers.ValidationError(
                    f"Día {numero}: el hotel '{hotel.nombre}' no está asociado al paquete."
                )

            items = sorted(dia.get("items", []), key=lambda item: item["hora_inicio"])
            fin_anterior, titulo_anterior = None, None
            for item in items:
                actividad, destino = item.get("actividad"), item.get("destino")
                if actividad and actividad.id not in actividades:
                    raise serializers.ValidationError(
                        f"Día {numero}: la actividad '{actividad.nombre}' no está asociada al paquete."
                    )
                if destino and destino.id not in destinos:
                    raise serializers.ValidationError(
                        f"Día {numero}: el destino '{destino.nombre}' no hace parte del paquete."
                    )
                inicio = minutos(item["hora_inicio"])
                fin = inicio + item["duracion_minutos"]
                if fin > 24 * 60:
                    raise serializers.ValidationError(
                        f"Día {numero}: '{item['titulo']}' termina después de la medianoche."
                    )
                if fin_anterior is not None and inicio < fin_anterior:
                    raise serializers.ValidationError(
                        f"Día {numero}: '{item['titulo']}' se cruza en horario con '{titulo_anterior}'."
                    )
                fin_anterior, titulo_anterior = fin, item["titulo"]
            dia["items"] = items
        return sorted(dias, key=lambda dia: dia["numero_dia"])

    @transaction.atomic
    def guardar(self):
        paquete = self.context["paquete"]
        datos = self.validated_data
        itinerario, _ = Itinerario.objects.get_or_create(paquete=paquete)
        itinerario.descripcion_general = datos.get("descripcion_general", "")
        itinerario.save()
        itinerario.dias.all().delete()
        for dia_datos in datos["dias"]:
            items = dia_datos.pop("items", [])
            dia = ItinerarioDia.objects.create(itinerario=itinerario, **dia_datos)
            ItinerarioItem.objects.bulk_create(ItinerarioItem(dia=dia, **item) for item in items)
        return itinerario
