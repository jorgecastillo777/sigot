from django.conf import settings
from django.db import transaction
from django.http import HttpResponse
from django.utils import timezone
from django_filters import rest_framework as filtros
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.comun.emails import enviar_correo
from apps.comun.pdf import generar_pdf
from apps.comun.permissions import PermisoPorRol, es_admin, operador_de, tiene_permiso
from apps.comun.utils import formato_cop, generar_codigo
from apps.usuarios.models import Rol, Usuario

from . import services
from .models import Cotizacion, Reserva
from .serializers import (
    CalcularReservaSerializer,
    CambiarEstadoSerializer,
    ConvertirCotizacionSerializer,
    CotizacionSerializer,
    ReservaCrearSerializer,
    ReservaListSerializer,
    ReservaSerializer,
    vigencia_por_defecto,
)


class ReservaFilter(filtros.FilterSet):
    paquete = filtros.NumberFilter(field_name="salida__paquete__id")
    fecha_desde = filtros.DateFilter(field_name="creado__date", lookup_expr="gte")
    fecha_hasta = filtros.DateFilter(field_name="creado__date", lookup_expr="lte")
    salida_desde = filtros.DateFilter(field_name="salida__fecha_salida", lookup_expr="gte")
    salida_hasta = filtros.DateFilter(field_name="salida__fecha_salida", lookup_expr="lte")

    class Meta:
        model = Reserva
        fields = ["estado", "tipo", "paquete", "cliente", "salida"]


def pdf_respuesta(contenido, nombre):
    respuesta = HttpResponse(contenido, content_type="application/pdf")
    respuesta["Content-Disposition"] = f'attachment; filename="{nombre}"'
    return respuesta


class ReservaViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    Reservas. El cliente ve las suyas; el operador, las de sus paquetes; el administrador, todas.
    Use POST /reservas/calcular/ para previsualizar valores antes de reservar.
    """

    permission_classes = [IsAuthenticated]
    filterset_class = ReservaFilter
    search_fields = [
        "codigo",
        "nombre_grupo",
        "cliente__email",
        "cliente__first_name",
        "cliente__last_name",
        "salida__paquete__nombre",
    ]
    ordering_fields = ["creado", "total", "salida__fecha_salida"]

    def get_serializer_class(self):
        if self.action == "list":
            return ReservaListSerializer
        if self.action == "create":
            return ReservaCrearSerializer
        return ReservaSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Reserva.objects.none()
        consulta = Reserva.objects.select_related(
            "cliente__rol", "salida__paquete__operador", "oferta"
        ).prefetch_related(
            "viajeros__seguros_aplicados__seguro", "historial__usuario", "pagos", "salida__paquete__imagenes"
        )
        usuario = self.request.user
        if es_admin(usuario):
            return consulta
        operador = operador_de(usuario)
        if operador and tiene_permiso(usuario, "reservas.gestionar"):
            return consulta.filter(salida__paquete__operador=operador)
        return consulta.filter(cliente=usuario)

    def create(self, request):
        serializer = ReservaCrearSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        usuario = request.user
        salida = datos["salida"]
        if tiene_permiso(usuario, "reservas.gestionar"):
            cliente = datos.get("cliente")
            if cliente is None:
                raise ValidationError({"cliente": "Seleccione el cliente al que pertenece la reserva."})
            if not es_admin(usuario) and salida.paquete.operador != operador_de(usuario):
                raise PermissionDenied("Solo puede registrar reservas de sus propios paquetes.")
        elif tiene_permiso(usuario, "reservas.crear"):
            cliente = usuario
        else:
            raise PermissionDenied("Su rol no puede realizar reservas.")
        reserva = services.crear_reserva(
            cliente=cliente,
            salida_id=salida.id,
            tipo=datos["tipo"],
            num_personas=datos["num_personas"],
            viajeros=[dict(v) for v in datos["viajeros"]],
            nombre_grupo=datos.get("nombre_grupo", ""),
            observaciones=datos.get("observaciones", ""),
            creada_por=usuario,
        )
        reserva = self.get_queryset().get(pk=reserva.pk)
        return Response(ReservaSerializer(reserva, context={"request": request}).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"], permission_classes=[AllowAny])
    def calcular(self, request):
        """Previsualiza subtotal, descuento, seguros y total sin crear la reserva."""
        serializer = CalcularReservaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        valores = services.calcular_valores(datos["paquete"], datos["num_personas"], datos["seguros_objetos"])
        oferta = valores.pop("oferta")
        valores["oferta"] = {"id": oferta.id, "titulo": oferta.titulo, "etiqueta": oferta.etiqueta} if oferta else None
        minimo = settings.SIGOT["MIN_PERSONAS_GRUPO"]
        valores["tipo_sugerido"] = Reserva.GRUPAL if datos["num_personas"] >= minimo else Reserva.INDIVIDUAL
        return Response(valores)

    @action(detail=True, methods=["post"], url_path="cambiar-estado")
    def cambiar_estado(self, request, pk=None):
        reserva = self.get_object()
        serializer = CambiarEstadoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        nuevo = serializer.validated_data["estado"]
        usuario = request.user
        gestor = es_admin(usuario) or (
            tiene_permiso(usuario, "reservas.gestionar") and reserva.salida.paquete.operador == operador_de(usuario)
        )
        if not gestor:
            if reserva.cliente_id != usuario.id or nuevo != Reserva.CANCELADA:
                raise PermissionDenied("Solo puede cancelar sus propias reservas.")
            if reserva.estado not in (Reserva.PENDIENTE, Reserva.CONFIRMADA):
                raise ValidationError({"estado": "Una reserva pagada solo puede cancelarla el operador. Contáctelo."})
        with transaction.atomic():
            reserva = services.cambiar_estado(reserva, nuevo, usuario, serializer.validated_data["comentario"])
            if nuevo == Reserva.PAGADA:
                from apps.pagos.models import Pago

                Pago.objects.create(
                    reserva=reserva,
                    referencia=generar_codigo("PAG"),
                    monto_centavos=int(reserva.total * 100),
                    proveedor=Pago.MANUAL,
                    estado=Pago.APROBADO,
                    metodo_pago="REGISTRO_MANUAL",
                )
        reserva = self.get_queryset().get(pk=reserva.pk)
        return Response(ReservaSerializer(reserva, context={"request": request}).data)

    @action(detail=True, methods=["get"])
    def comprobante(self, request, pk=None):
        """Comprobante de la reserva en PDF."""
        reserva = self.get_object()
        viajeros = [["Viajero", "Documento", "Titular", "Seguros"]] + [
            [
                f"{v.nombres} {v.apellidos}",
                f"{v.tipo_documento} {v.numero_documento}",
                "Sí" if v.es_titular else "No",
                ", ".join(s.seguro.nombre for s in v.seguros_aplicados.all()) or "Sin seguro",
            ]
            for v in reserva.viajeros.all()
        ]
        contenido = generar_pdf(
            f"Comprobante de reserva {reserva.codigo}",
            secciones=[
                {
                    "titulo": "Datos de la reserva",
                    "tipo": "datos",
                    "filas": [
                        ("Cliente", reserva.cliente.nombre_completo),
                        ("Paquete", reserva.salida.paquete.nombre),
                        ("Operador", reserva.salida.paquete.operador.razon_social),
                        ("Salida", reserva.salida.fecha_salida.strftime("%d/%m/%Y")),
                        ("Regreso", reserva.salida.fecha_regreso.strftime("%d/%m/%Y")),
                        (
                            "Tipo",
                            reserva.get_tipo_display() + (f" ({reserva.nombre_grupo})" if reserva.nombre_grupo else ""),
                        ),
                        ("Personas", reserva.num_personas),
                        ("Estado", reserva.get_estado_display()),
                    ],
                },
                {
                    "titulo": "Valores",
                    "tipo": "datos",
                    "filas": [
                        ("Precio por persona", formato_cop(reserva.precio_persona)),
                        ("Subtotal", formato_cop(reserva.subtotal)),
                        ("Descuento", formato_cop(reserva.descuento)),
                        ("Seguros", formato_cop(reserva.total_seguros)),
                        ("Total", formato_cop(reserva.total)),
                    ],
                },
                {"titulo": "Viajeros", "tipo": "tabla", "filas": viajeros},
            ],
        )
        return pdf_respuesta(contenido, f"reserva-{reserva.codigo}.pdf")


class CotizacionViewSet(viewsets.ModelViewSet):
    """Cotizaciones que el operador prepara para un cliente; se pueden enviar por correo y convertir en reserva."""

    serializer_class = CotizacionSerializer
    permission_classes = [PermisoPorRol]
    permiso_lectura = "cotizaciones.gestionar"
    permiso_escritura = "cotizaciones.gestionar"
    filterset_fields = ["estado", "paquete"]
    search_fields = ["codigo", "nombre_cliente", "email_cliente", "paquete__nombre"]
    ordering_fields = ["creado", "total", "vigencia_hasta"]

    def propietario_de(self, obj):
        return obj.operador

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Cotizacion.objects.none()
        consulta = Cotizacion.objects.select_related("operador", "paquete", "salida", "seguro", "reserva")
        if es_admin(self.request.user):
            return consulta
        return consulta.filter(operador=operador_de(self.request.user))

    def _guardar(self, serializer, **extra):
        datos = serializer.validated_data
        paquete = datos.get("paquete") or serializer.instance.paquete
        personas = datos.get("num_personas") or serializer.instance.num_personas
        seguro = datos["seguro"] if "seguro" in datos else getattr(serializer.instance, "seguro", None)
        valores = services.calcular_valores(paquete, personas, [[seguro]] * personas if seguro else None)
        serializer.save(
            operador=paquete.operador,
            precio_persona=valores["precio_persona"],
            subtotal=valores["subtotal"],
            descuento=valores["descuento"],
            total_seguros=valores["total_seguros"],
            total=valores["total"],
            **extra,
        )

    def perform_create(self, serializer):
        extra = {"codigo": generar_codigo("COT"), "creada_por": self.request.user}
        if not serializer.validated_data.get("vigencia_hasta"):
            extra["vigencia_hasta"] = vigencia_por_defecto()
        self._guardar(serializer, **extra)

    def perform_update(self, serializer):
        self._guardar(serializer)

    def _pdf(self, cotizacion):
        return generar_pdf(
            f"Cotización {cotizacion.codigo}",
            subtitulo=f"{cotizacion.operador.razon_social} · Válida hasta el {cotizacion.vigencia_hasta:%d/%m/%Y}",
            secciones=[
                {
                    "titulo": "Cliente",
                    "tipo": "datos",
                    "filas": [
                        ("Nombre", cotizacion.nombre_cliente),
                        ("Correo", cotizacion.email_cliente),
                        ("Teléfono", cotizacion.telefono_cliente or "-"),
                    ],
                },
                {
                    "titulo": "Paquete cotizado",
                    "tipo": "datos",
                    "filas": [
                        ("Paquete", cotizacion.paquete.nombre),
                        ("Duración", f"{cotizacion.paquete.duracion_dias} días / {cotizacion.paquete.noches} noches"),
                        (
                            "Fecha de salida",
                            cotizacion.salida.fecha_salida.strftime("%d/%m/%Y") if cotizacion.salida else "Por definir",
                        ),
                        ("Personas", cotizacion.num_personas),
                        ("Seguro", cotizacion.seguro.nombre if cotizacion.seguro else "Sin seguro"),
                        ("Incluye", cotizacion.paquete.incluye or "-"),
                    ],
                },
                {
                    "titulo": "Valores",
                    "tipo": "datos",
                    "filas": [
                        ("Precio por persona", formato_cop(cotizacion.precio_persona)),
                        ("Subtotal", formato_cop(cotizacion.subtotal)),
                        ("Descuento", formato_cop(cotizacion.descuento)),
                        ("Seguros", formato_cop(cotizacion.total_seguros)),
                        ("Total", formato_cop(cotizacion.total)),
                    ],
                },
                {"titulo": "Observaciones", "tipo": "datos", "filas": [("Notas", cotizacion.observaciones or "-")]},
            ],
        )

    @action(detail=True, methods=["get"])
    def pdf(self, request, pk=None):
        cotizacion = self.get_object()
        return pdf_respuesta(self._pdf(cotizacion), f"cotizacion-{cotizacion.codigo}.pdf")

    @action(detail=True, methods=["post"])
    def enviar(self, request, pk=None):
        """Envía la cotización en PDF al correo del cliente."""
        cotizacion = self.get_object()
        if cotizacion.estado == Cotizacion.CONVERTIDA:
            raise ValidationError("La cotización ya fue convertida en reserva.")
        enviado = enviar_correo(
            f"Cotización {cotizacion.codigo}",
            cotizacion.email_cliente,
            f"Tu cotización para {cotizacion.paquete.nombre}",
            f"Hola {cotizacion.nombre_cliente}, adjuntamos la cotización solicitada. "
            f"Es válida hasta el {cotizacion.vigencia_hasta:%d/%m/%Y}.",
            detalles=[("Total", formato_cop(cotizacion.total)), ("Personas", cotizacion.num_personas)],
            boton_texto="Ver el paquete",
            boton_url=f"{settings.FRONTEND_URL}/paquetes/{cotizacion.paquete_id}",
            adjuntos=[(f"cotizacion-{cotizacion.codigo}.pdf", self._pdf(cotizacion), "application/pdf")],
        )
        if not enviado:
            return Response({"detail": "No se pudo enviar el correo. Intente más tarde.", "errores": None}, status=502)
        if cotizacion.estado == Cotizacion.BORRADOR:
            cotizacion.estado = Cotizacion.ENVIADA
            cotizacion.save(update_fields=["estado", "actualizado"])
        return Response(self.get_serializer(cotizacion).data)

    @action(detail=True, methods=["post"], url_path="cambiar-estado")
    def cambiar_estado(self, request, pk=None):
        cotizacion = self.get_object()
        estado = request.data.get("estado")
        if estado not in (Cotizacion.ACEPTADA, Cotizacion.RECHAZADA, Cotizacion.ENVIADA):
            raise ValidationError({"estado": "Estado no válido. Use ENVIADA, ACEPTADA o RECHAZADA."})
        if cotizacion.estado == Cotizacion.CONVERTIDA:
            raise ValidationError("La cotización ya fue convertida en reserva.")
        cotizacion.estado = estado
        cotizacion.save(update_fields=["estado", "actualizado"])
        return Response(self.get_serializer(cotizacion).data)

    @action(detail=True, methods=["post"])
    def convertir(self, request, pk=None):
        """Crea la reserva a partir de la cotización (el cliente debe estar registrado con el mismo correo)."""
        cotizacion = self.get_object()
        if cotizacion.estado == Cotizacion.CONVERTIDA:
            raise ValidationError("La cotización ya fue convertida en reserva.")
        if cotizacion.estado == Cotizacion.RECHAZADA:
            raise ValidationError("La cotización fue rechazada por el cliente. Cree una nueva si desea retomarla.")
        if cotizacion.vigencia_hasta < timezone.localdate():
            raise ValidationError("La cotización está vencida.")
        serializer = ConvertirCotizacionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        salida = datos.get("salida") or cotizacion.salida
        if salida is None or salida.paquete_id != cotizacion.paquete_id:
            raise ValidationError({"salida": "Seleccione una salida del paquete cotizado."})
        cliente = Usuario.objects.filter(
            email__iexact=cotizacion.email_cliente, is_active=True, rol__codigo=Rol.CLIENTE
        ).first()
        if cliente is None:
            raise ValidationError(
                f"El cliente debe registrarse en SIGOT con el correo {cotizacion.email_cliente} "
                "para convertir la cotización."
            )
        viajeros = [dict(v) for v in datos["viajeros"]]
        if cotizacion.seguro:
            for viajero in viajeros:
                viajero.setdefault("seguros", [cotizacion.seguro])
        minimo = settings.SIGOT["MIN_PERSONAS_GRUPO"]
        tipo = Reserva.GRUPAL if cotizacion.num_personas >= minimo else Reserva.INDIVIDUAL
        with transaction.atomic():
            reserva = services.crear_reserva(
                cliente=cliente,
                salida_id=salida.id,
                tipo=tipo,
                num_personas=cotizacion.num_personas,
                viajeros=viajeros,
                nombre_grupo=datos.get("nombre_grupo") or f"Grupo {cotizacion.nombre_cliente}",
                observaciones=f"Generada desde la cotización {cotizacion.codigo}",
                creada_por=request.user,
            )
            cotizacion.reserva = reserva
            cotizacion.estado = Cotizacion.CONVERTIDA
            cotizacion.save(update_fields=["reserva", "estado", "actualizado"])
        return Response(self.get_serializer(cotizacion).data, status=status.HTTP_201_CREATED)
