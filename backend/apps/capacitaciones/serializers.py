from rest_framework import serializers

from apps.usuarios.models import Usuario

from .models import Capacitacion, Participante


class ParticipanteSerializer(serializers.ModelSerializer):
    usuario_nombre = serializers.CharField(source="usuario.nombre_completo", read_only=True)
    usuario_email = serializers.EmailField(source="usuario.email", read_only=True)
    usuario_rol = serializers.CharField(source="usuario.codigo_rol", read_only=True)

    class Meta:
        model = Participante
        fields = [
            "id",
            "usuario",
            "usuario_nombre",
            "usuario_email",
            "usuario_rol",
            "fecha_inscripcion",
            "asistio",
            "observaciones",
        ]
        read_only_fields = ["fecha_inscripcion"]


class CapacitacionSerializer(serializers.ModelSerializer):
    modalidad_display = serializers.CharField(source="get_modalidad_display", read_only=True)
    dirigida_a_display = serializers.CharField(source="get_dirigida_a_display", read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)
    inscritos = serializers.SerializerMethodField()
    asistentes = serializers.SerializerMethodField()
    porcentaje_asistencia = serializers.SerializerMethodField()
    cupos_disponibles = serializers.SerializerMethodField()
    inscrito = serializers.SerializerMethodField()

    class Meta:
        model = Capacitacion
        fields = [
            "id",
            "titulo",
            "descripcion",
            "instructor",
            "modalidad",
            "modalidad_display",
            "lugar",
            "enlace",
            "fecha",
            "hora_inicio",
            "hora_fin",
            "cupo",
            "dirigida_a",
            "dirigida_a_display",
            "estado",
            "estado_display",
            "inscritos",
            "asistentes",
            "porcentaje_asistencia",
            "cupos_disponibles",
            "inscrito",
            "creado",
        ]
        read_only_fields = ["creado"]

    def _participantes(self, obj):
        return list(obj.participantes.all())

    def get_inscritos(self, obj):
        return len(self._participantes(obj))

    def get_asistentes(self, obj):
        return sum(1 for p in self._participantes(obj) if p.asistio)

    def get_porcentaje_asistencia(self, obj):
        registrados = [p for p in self._participantes(obj) if p.asistio is not None]
        if not registrados:
            return None
        return round(100 * sum(1 for p in registrados if p.asistio) / len(registrados), 1)

    def get_cupos_disponibles(self, obj):
        return max(obj.cupo - len(self._participantes(obj)), 0)

    def get_inscrito(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return any(p.usuario_id == request.user.id for p in self._participantes(obj))

    def validate(self, attrs):
        inicio = attrs.get("hora_inicio", getattr(self.instance, "hora_inicio", None))
        fin = attrs.get("hora_fin", getattr(self.instance, "hora_fin", None))
        if inicio and fin and fin <= inicio:
            raise serializers.ValidationError(
                {"hora_fin": "La hora de finalización debe ser posterior a la de inicio."}
            )
        modalidad = attrs.get("modalidad", getattr(self.instance, "modalidad", Capacitacion.VIRTUAL))
        if modalidad == Capacitacion.PRESENCIAL and not attrs.get("lugar", getattr(self.instance, "lugar", "")):
            raise serializers.ValidationError({"lugar": "Indique el lugar de la capacitación presencial."})
        if modalidad == Capacitacion.VIRTUAL and not attrs.get("enlace", getattr(self.instance, "enlace", "")):
            raise serializers.ValidationError({"enlace": "Indique el enlace de la sesión virtual."})
        cupo = attrs.get("cupo")
        if self.instance and cupo is not None and cupo < self.instance.participantes.count():
            raise serializers.ValidationError({"cupo": "El cupo no puede ser menor que los inscritos actuales."})
        return attrs


class AgregarParticipanteSerializer(serializers.Serializer):
    usuario = serializers.PrimaryKeyRelatedField(queryset=Usuario.objects.filter(is_active=True))


class AsistenciaSerializer(serializers.Serializer):
    participante = serializers.IntegerField()
    asistio = serializers.BooleanField()
    observaciones = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")


class MiCapacitacionSerializer(serializers.ModelSerializer):
    capacitacion = CapacitacionSerializer(read_only=True)

    class Meta:
        model = Participante
        fields = ["id", "capacitacion", "fecha_inscripcion", "asistio"]
