"""
Reglas de negocio de las reservas: cálculo automático de valores, creación con control
de cupos (sin sobreventa) y cambios de estado con historial.
"""

import logging
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.comun.emails import enviar_correo
from apps.comun.utils import formato_cop, generar_codigo, redondear
from apps.paquetes.models import Paquete, SalidaPaquete

from .models import HistorialEstadoReserva, Reserva, SeguroViajero, Viajero

logger = logging.getLogger("sigot.reservas")
MIN_GRUPO = settings.SIGOT["MIN_PERSONAS_GRUPO"]


def calcular_valores(paquete, num_personas, seguros_por_viajero=None, fecha=None):
    """
    subtotal       = precio por persona x personas
    descuento      = descuento de la mejor oferta vigente x personas
    total_seguros  = suma del costo de los seguros elegidos por cada viajero
    total          = subtotal - descuento + total_seguros
    """
    precio = paquete.precio_persona
    oferta = paquete.mejor_oferta(fecha)
    descuento_unitario = oferta.descuento_para(precio) if oferta else Decimal("0")
    total_seguros = Decimal("0")
    detalle_seguros = []
    for indice, seguros in enumerate(seguros_por_viajero or [], start=1):
        for seguro in seguros:
            costo = seguro.calcular_costo(paquete.duracion_dias)
            total_seguros += costo
            detalle_seguros.append({"viajero": indice, "seguro": seguro.id, "nombre": seguro.nombre, "costo": costo})
    subtotal = precio * num_personas
    descuento = descuento_unitario * num_personas
    return {
        "precio_persona": redondear(precio),
        "num_personas": num_personas,
        "subtotal": redondear(subtotal),
        "descuento": redondear(descuento),
        "oferta": oferta,
        "total_seguros": redondear(total_seguros),
        "detalle_seguros": detalle_seguros,
        "total": redondear(subtotal - descuento + total_seguros),
    }


def validar_tipo(tipo, num_personas, nombre_grupo):
    if tipo == Reserva.GRUPAL:
        if num_personas < MIN_GRUPO:
            raise ValidationError({"num_personas": f"Una reserva grupal debe tener al menos {MIN_GRUPO} personas."})
        if not nombre_grupo:
            raise ValidationError({"nombre_grupo": "Indique el nombre del grupo."})
    elif num_personas >= MIN_GRUPO:
        raise ValidationError({"tipo": f"Desde {MIN_GRUPO} personas la reserva debe registrarse como grupal."})


def validar_seguros(paquete, viajeros):
    permitidos = set(paquete.seguros.values_list("id", flat=True))
    for viajero in viajeros:
        for seguro in viajero.get("seguros", []):
            if not seguro.activo:
                raise ValidationError({"viajeros": f"El seguro '{seguro.nombre}' no está disponible."})
            if permitidos and seguro.id not in permitidos:
                raise ValidationError({"viajeros": f"El seguro '{seguro.nombre}' no está asociado a este paquete."})


@transaction.atomic
def crear_reserva(
    *, cliente, salida_id, tipo, num_personas, viajeros, nombre_grupo="", observaciones="", creada_por=None
):
    # Bloquea la salida mientras se reserva para que dos personas no tomen el mismo cupo.
    salida = SalidaPaquete.objects.select_for_update().select_related("paquete__operador").get(pk=salida_id)
    paquete = salida.paquete
    if not (paquete.estado == Paquete.PUBLICADO and paquete.operador.aprobado):
        raise ValidationError({"salida": "El paquete no está disponible para reservas."})
    if not salida.activa or salida.fecha_salida <= timezone.localdate():
        raise ValidationError({"salida": "La fecha de salida seleccionada ya no está disponible."})
    if num_personas < paquete.personas_minimas:
        raise ValidationError({"num_personas": f"Este paquete requiere mínimo {paquete.personas_minimas} personas."})
    validar_tipo(tipo, num_personas, nombre_grupo)
    if len(viajeros) != num_personas:
        raise ValidationError({"viajeros": f"Registre los datos de los {num_personas} viajeros."})
    if salida.cupos_disponibles < num_personas:
        raise ValidationError({"num_personas": f"Solo quedan {salida.cupos_disponibles} cupos para esta fecha."})
    validar_seguros(paquete, viajeros)

    valores = calcular_valores(paquete, num_personas, [v.get("seguros", []) for v in viajeros])
    reserva = Reserva.objects.create(
        codigo=generar_codigo("RES"),
        cliente=cliente,
        salida=salida,
        tipo=tipo,
        nombre_grupo=nombre_grupo if tipo == Reserva.GRUPAL else "",
        num_personas=num_personas,
        precio_persona=valores["precio_persona"],
        subtotal=valores["subtotal"],
        descuento=valores["descuento"],
        total_seguros=valores["total_seguros"],
        total=valores["total"],
        oferta=valores["oferta"],
        observaciones=observaciones,
        creada_por=creada_por or cliente,
    )
    if not any(v.get("es_titular") for v in viajeros):
        viajeros[0]["es_titular"] = True
    for datos in viajeros:
        datos = dict(datos)
        seguros = datos.pop("seguros", [])
        viajero = Viajero.objects.create(reserva=reserva, **datos)
        SeguroViajero.objects.bulk_create(
            SeguroViajero(viajero=viajero, seguro=s, costo_aplicado=s.calcular_costo(paquete.duracion_dias))
            for s in seguros
        )
    salida.cupos_disponibles -= num_personas
    salida.save(update_fields=["cupos_disponibles", "actualizado"])
    HistorialEstadoReserva.objects.create(
        reserva=reserva, estado_nuevo=Reserva.PENDIENTE, usuario=creada_por or cliente, comentario="Reserva creada"
    )
    transaction.on_commit(lambda: notificar_reserva_creada(reserva))
    return reserva


@transaction.atomic
def cambiar_estado(reserva, nuevo_estado, usuario=None, comentario=""):
    reserva = Reserva.objects.select_for_update().select_related("salida__paquete", "cliente").get(pk=reserva.pk)
    anterior = reserva.estado
    if nuevo_estado not in Reserva.TRANSICIONES[anterior]:
        etiquetas = dict(Reserva.ESTADOS)
        raise ValidationError(
            {"estado": f"No se puede pasar de '{etiquetas[anterior]}' a '{etiquetas.get(nuevo_estado, nuevo_estado)}'."}
        )
    if nuevo_estado == Reserva.COMPLETADA and reserva.salida.fecha_salida > timezone.localdate():
        raise ValidationError({"estado": "Solo se puede completar una reserva cuando el viaje ya inició."})

    reserva.estado = nuevo_estado
    reserva.save(update_fields=["estado", "actualizado"])
    if nuevo_estado == Reserva.CANCELADA:
        SalidaPaquete.objects.filter(pk=reserva.salida_id).update(
            cupos_disponibles=F("cupos_disponibles") + reserva.num_personas
        )
    HistorialEstadoReserva.objects.create(
        reserva=reserva,
        estado_anterior=anterior,
        estado_nuevo=nuevo_estado,
        usuario=usuario,
        comentario=comentario[:255],
    )
    transaction.on_commit(lambda: notificar_cambio_estado(reserva))
    return reserva


def detalles_reserva(reserva):
    return [
        ("Código", reserva.codigo),
        ("Paquete", reserva.salida.paquete.nombre),
        ("Fecha de salida", reserva.salida.fecha_salida.strftime("%d/%m/%Y")),
        ("Personas", reserva.num_personas),
        ("Total", formato_cop(reserva.total)),
        ("Estado", reserva.get_estado_display()),
    ]


def notificar_reserva_creada(reserva):
    enviar_correo(
        f"Reserva {reserva.codigo} recibida",
        reserva.cliente.email,
        "¡Recibimos tu solicitud de reserva!",
        f"Hola {reserva.cliente.first_name}, tu reserva quedó registrada. Puedes pagarla en línea desde tu panel "
        "o esperar la confirmación del operador.",
        detalles=detalles_reserva(reserva),
        boton_texto="Ver mi reserva",
        boton_url=f"{settings.FRONTEND_URL}/panel/reservas/{reserva.id}",
    )


def notificar_cambio_estado(reserva):
    enviar_correo(
        f"Reserva {reserva.codigo}: {reserva.get_estado_display()}",
        reserva.cliente.email,
        "Tu reserva cambió de estado",
        f"Hola {reserva.cliente.first_name}, tu reserva ahora está en estado: {reserva.get_estado_display()}.",
        detalles=detalles_reserva(reserva),
        boton_texto="Ver mi reserva",
        boton_url=f"{settings.FRONTEND_URL}/panel/reservas/{reserva.id}",
    )
