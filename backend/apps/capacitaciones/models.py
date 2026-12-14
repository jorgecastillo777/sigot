from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q

from apps.comun.models import ModeloBase


class Capacitacion(ModeloBase):
    PRESENCIAL, VIRTUAL = "PRESENCIAL", "VIRTUAL"
    MODALIDADES = [(PRESENCIAL, "Presencial"), (VIRTUAL, "Virtual")]
    OPERADORES, CLIENTES, TODOS = "OPERADORES", "CLIENTES", "TODOS"
    PUBLICOS = [(OPERADORES, "Operadores turísticos"), (CLIENTES, "Clientes"), (TODOS, "Operadores y clientes")]
    PROGRAMADA, FINALIZADA, CANCELADA = "PROGRAMADA", "FINALIZADA", "CANCELADA"
    ESTADOS = [(PROGRAMADA, "Programada"), (FINALIZADA, "Finalizada"), (CANCELADA, "Cancelada")]

    titulo = models.CharField("título", max_length=150)
    descripcion = models.TextField("descripción")
    instructor = models.CharField(max_length=120)
    modalidad = models.CharField(max_length=10, choices=MODALIDADES, default=VIRTUAL)
    lugar = models.CharField(max_length=200, blank=True)
    enlace = models.URLField("enlace de la sesión virtual", blank=True)
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    cupo = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    dirigida_a = models.CharField(max_length=10, choices=PUBLICOS, default=TODOS)
    estado = models.CharField(max_length=10, choices=ESTADOS, default=PROGRAMADA)
    creada_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = "capacitación"
        verbose_name_plural = "capacitaciones"
        ordering = ["-fecha", "-hora_inicio"]
        constraints = [
            models.CheckConstraint(condition=Q(hora_fin__gt=F("hora_inicio")), name="capacitacion_horario_valido")
        ]

    def __str__(self):
        return f"{self.titulo} ({self.fecha:%d/%m/%Y})"


class Participante(models.Model):
    capacitacion = models.ForeignKey(Capacitacion, on_delete=models.CASCADE, related_name="participantes")
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="capacitaciones")
    fecha_inscripcion = models.DateTimeField(auto_now_add=True)
    asistio = models.BooleanField(null=True, blank=True, help_text="Vacío = asistencia aún no registrada.")
    observaciones = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = "participante"
        verbose_name_plural = "participantes"
        ordering = ["usuario__first_name"]
        constraints = [models.UniqueConstraint(fields=["capacitacion", "usuario"], name="participante_unico")]

    def __str__(self):
        return f"{self.usuario} en {self.capacitacion}"
