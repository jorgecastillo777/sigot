"""
Consultas de los reportes. Cada función devuelve:
    {"titulo", "columnas": [{"clave", "titulo", "tipo"}], "filas": [dict], "resumen": dict}
tipo de columna: texto | numero | moneda | fecha | porcentaje
"""

from datetime import date, timedelta

from django.db.models import Count, DecimalField, Q, Sum, Value
from django.db.models.functions import Coalesce, TruncMonth
from django.utils import timezone
from django.utils.dateparse import parse_date

from apps.capacitaciones.models import Capacitacion
from apps.paquetes.models import Paquete, SalidaPaquete
from apps.reservas.models import Reserva
from apps.servicios.models import Actividad
from apps.usuarios.models import Rol, Usuario

ESTADOS_PAGADOS = [Reserva.PAGADA, Reserva.COMPLETADA]
CERO = Value(0, output_field=DecimalField(max_digits=14, decimal_places=2))
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def rango_fechas(parametros):
    hoy = timezone.localdate()
    hasta = parse_date(parametros.get("fecha_hasta") or "") or hoy
    desde = parse_date(parametros.get("fecha_desde") or "") or (hasta - timedelta(days=365))
    if desde > hasta:
        desde, hasta = hasta, desde
    return desde, hasta


def reservas_base(operador, desde, hasta):
    consulta = Reserva.objects.filter(creado__date__gte=desde, creado__date__lte=hasta)
    if operador is not None:
        consulta = consulta.filter(salida__paquete__operador=operador)
    return consulta


def col(clave, titulo, tipo="texto"):
    return {"clave": clave, "titulo": titulo, "tipo": tipo}


def reporte_reservas(operador, parametros):
    desde, hasta = rango_fechas(parametros)
    consulta = reservas_base(operador, desde, hasta).select_related("cliente", "salida__paquete")
    if parametros.get("estado"):
        consulta = consulta.filter(estado=parametros["estado"])
    if parametros.get("paquete"):
        consulta = consulta.filter(salida__paquete_id=parametros["paquete"])
    filas = [
        {
            "codigo": r.codigo,
            "fecha": timezone.localtime(r.creado).date(),
            "cliente": r.cliente.nombre_completo,
            "paquete": r.salida.paquete.nombre,
            "salida": r.salida.fecha_salida,
            "tipo": r.get_tipo_display(),
            "personas": r.num_personas,
            "total": r.total,
            "estado": r.get_estado_display(),
        }
        for r in consulta.order_by("-creado")
    ]
    por_estado = {etiqueta: 0 for _, etiqueta in Reserva.ESTADOS}
    for fila in filas:
        por_estado[fila["estado"]] += 1
    return {
        "titulo": "Reporte de reservas",
        "columnas": [
            col("codigo", "Código"),
            col("fecha", "Fecha", "fecha"),
            col("cliente", "Cliente"),
            col("paquete", "Paquete"),
            col("salida", "Salida", "fecha"),
            col("tipo", "Tipo"),
            col("personas", "Personas", "numero"),
            col("total", "Total", "moneda"),
            col("estado", "Estado"),
        ],
        "filas": filas,
        "resumen": {
            "total_reservas": len(filas),
            "total_personas": sum(f["personas"] for f in filas),
            "valor_total": sum((f["total"] for f in filas), 0),
            "por_estado": por_estado,
        },
    }


def reporte_ingresos(operador, parametros):
    desde, hasta = rango_fechas(parametros)
    agrupar = parametros.get("agrupar", "mes")
    consulta = reservas_base(operador, desde, hasta).filter(estado__in=ESTADOS_PAGADOS)
    if agrupar == "paquete":
        datos = (
            consulta.values("salida__paquete__nombre")
            .annotate(reservas=Count("id"), personas=Sum("num_personas"), ingresos=Sum("total"))
            .order_by("-ingresos")
        )
        filas = [
            {"periodo": d["salida__paquete__nombre"], **{k: d[k] for k in ("reservas", "personas", "ingresos")}}
            for d in datos
        ]
        titulo_grupo = "Paquete"
    elif agrupar == "operador" and operador is None:
        datos = (
            consulta.values("salida__paquete__operador__razon_social")
            .annotate(reservas=Count("id"), personas=Sum("num_personas"), ingresos=Sum("total"))
            .order_by("-ingresos")
        )
        filas = [
            {
                "periodo": d["salida__paquete__operador__razon_social"],
                **{k: d[k] for k in ("reservas", "personas", "ingresos")},
            }
            for d in datos
        ]
        titulo_grupo = "Operador"
    else:
        datos = (
            consulta.annotate(mes=TruncMonth("creado"))
            .values("mes")
            .annotate(reservas=Count("id"), personas=Sum("num_personas"), ingresos=Sum("total"))
            .order_by("mes")
        )
        filas = [
            {
                "periodo": f"{MESES[d['mes'].month - 1]} {d['mes'].year}",
                **{k: d[k] for k in ("reservas", "personas", "ingresos")},
            }
            for d in datos
        ]
        titulo_grupo = "Mes"
    return {
        "titulo": "Reporte de ingresos",
        "columnas": [
            col("periodo", titulo_grupo),
            col("reservas", "Reservas pagadas", "numero"),
            col("personas", "Personas", "numero"),
            col("ingresos", "Ingresos", "moneda"),
        ],
        "filas": filas,
        "resumen": {
            "ingresos_totales": sum((f["ingresos"] or 0 for f in filas), 0),
            "reservas": sum(f["reservas"] for f in filas),
        },
    }


def reporte_paquetes_mas_vendidos(operador, parametros):
    desde, hasta = rango_fechas(parametros)
    limite = int(parametros.get("limite") or 10)
    filtro = Q(salidas__reservas__creado__date__gte=desde, salidas__reservas__creado__date__lte=hasta) & ~Q(
        salidas__reservas__estado=Reserva.CANCELADA
    )
    consulta = Paquete.objects.select_related("operador")
    if operador is not None:
        consulta = consulta.filter(operador=operador)
    datos = (
        consulta.annotate(
            reservas=Count("salidas__reservas", filter=filtro),
            personas=Coalesce(Sum("salidas__reservas__num_personas", filter=filtro), 0),
            ingresos=Coalesce(
                Sum("salidas__reservas__total", filter=filtro & Q(salidas__reservas__estado__in=ESTADOS_PAGADOS)), CERO
            ),
        )
        .filter(reservas__gt=0)
        .order_by("-personas", "-ingresos")[:limite]
    )
    filas = [
        {
            "paquete": p.nombre,
            "operador": p.operador.razon_social,
            "reservas": p.reservas,
            "personas": p.personas,
            "ingresos": p.ingresos,
        }
        for p in datos
    ]
    return {
        "titulo": "Paquetes más vendidos",
        "columnas": [
            col("paquete", "Paquete"),
            col("operador", "Operador"),
            col("reservas", "Reservas", "numero"),
            col("personas", "Viajeros", "numero"),
            col("ingresos", "Ingresos (pagados)", "moneda"),
        ],
        "filas": filas,
        "resumen": {"paquetes": len(filas)},
    }


def reporte_clientes(operador, parametros):
    desde, hasta = rango_fechas(parametros)
    filtro = Q(reservas__creado__date__gte=desde, reservas__creado__date__lte=hasta)
    if operador is not None:
        filtro &= Q(reservas__salida__paquete__operador=operador)
    datos = (
        Usuario.objects.filter(rol__codigo=Rol.CLIENTE)
        .annotate(
            num_reservas=Count("reservas", filter=filtro, distinct=True),
            viajeros=Coalesce(Sum("reservas__num_personas", filter=filtro), 0),
            gastado=Coalesce(Sum("reservas__total", filter=filtro & Q(reservas__estado__in=ESTADOS_PAGADOS)), CERO),
        )
        .filter(num_reservas__gt=0)
        .order_by("-gastado")
    )
    filas = [
        {
            "cliente": u.nombre_completo,
            "email": u.email,
            "telefono": u.telefono or "-",
            "reservas": u.num_reservas,
            "viajeros": u.viajeros,
            "gastado": u.gastado,
            "registro": timezone.localtime(u.date_joined).date(),
        }
        for u in datos
    ]
    nuevos = Usuario.objects.filter(
        rol__codigo=Rol.CLIENTE, date_joined__date__gte=desde, date_joined__date__lte=hasta
    ).count()
    return {
        "titulo": "Reporte de clientes",
        "columnas": [
            col("cliente", "Cliente"),
            col("email", "Correo"),
            col("telefono", "Teléfono"),
            col("reservas", "Reservas", "numero"),
            col("viajeros", "Viajeros", "numero"),
            col("gastado", "Total pagado", "moneda"),
            col("registro", "Registro", "fecha"),
        ],
        "filas": filas,
        "resumen": {"clientes_con_reservas": len(filas), "clientes_nuevos": nuevos if operador is None else None},
    }


def reporte_actividades(operador, parametros):
    desde, hasta = rango_fechas(parametros)
    filtro = Q(
        paquetes__salidas__reservas__creado__date__gte=desde, paquetes__salidas__reservas__creado__date__lte=hasta
    ) & ~Q(paquetes__salidas__reservas__estado=Reserva.CANCELADA)
    consulta = Actividad.objects.select_related("destino")
    if operador is not None:
        consulta = consulta.filter(paquetes__operador=operador).distinct()
    datos = consulta.annotate(
        num_paquetes=Count("paquetes", distinct=True),
        num_reservas=Count("paquetes__salidas__reservas", filter=filtro, distinct=True),
        viajeros=Coalesce(Sum("paquetes__salidas__reservas__num_personas", filter=filtro), 0),
    ).order_by("-viajeros", "nombre")
    filas = [
        {
            "actividad": a.nombre,
            "destino": a.destino.nombre,
            "tipo": a.get_tipo_display(),
            "precio": a.precio,
            "paquetes": a.num_paquetes,
            "reservas": a.num_reservas,
            "viajeros": a.viajeros,
        }
        for a in datos
    ]
    return {
        "titulo": "Estadísticas de actividades",
        "columnas": [
            col("actividad", "Actividad"),
            col("destino", "Destino"),
            col("tipo", "Tipo"),
            col("precio", "Precio", "moneda"),
            col("paquetes", "Paquetes", "numero"),
            col("reservas", "Reservas", "numero"),
            col("viajeros", "Viajeros", "numero"),
        ],
        "filas": filas,
        "resumen": {"actividades": len(filas), "viajeros": sum(f["viajeros"] for f in filas)},
    }


def reporte_capacitaciones(operador, parametros):
    desde, hasta = rango_fechas(parametros)
    datos = (
        Capacitacion.objects.filter(fecha__gte=desde, fecha__lte=hasta)
        .annotate(
            num_inscritos=Count("participantes"),
            num_asistentes=Count("participantes", filter=Q(participantes__asistio=True)),
        )
        .order_by("-fecha")
    )
    filas = [
        {
            "capacitacion": c.titulo,
            "fecha": c.fecha,
            "modalidad": c.get_modalidad_display(),
            "dirigida_a": c.get_dirigida_a_display(),
            "inscritos": c.num_inscritos,
            "asistentes": c.num_asistentes,
            "asistencia": round(100 * c.num_asistentes / c.num_inscritos, 1) if c.num_inscritos else 0,
            "estado": c.get_estado_display(),
        }
        for c in datos
    ]
    return {
        "titulo": "Historial de capacitaciones",
        "columnas": [
            col("capacitacion", "Capacitación"),
            col("fecha", "Fecha", "fecha"),
            col("modalidad", "Modalidad"),
            col("dirigida_a", "Dirigida a"),
            col("inscritos", "Inscritos", "numero"),
            col("asistentes", "Asistentes", "numero"),
            col("asistencia", "% asistencia", "porcentaje"),
            col("estado", "Estado"),
        ],
        "filas": filas,
        "resumen": {"capacitaciones": len(filas), "inscritos": sum(f["inscritos"] for f in filas)},
    }


REPORTES = {
    "reservas": reporte_reservas,
    "ingresos": reporte_ingresos,
    "paquetes-mas-vendidos": reporte_paquetes_mas_vendidos,
    "clientes": reporte_clientes,
    "actividades": reporte_actividades,
    "capacitaciones": reporte_capacitaciones,
}
SOLO_ADMIN = {"capacitaciones"}


def dashboard(operador):
    """Indicadores principales del mes y tendencia de los últimos 12 meses."""
    hoy = timezone.localdate()
    inicio_mes = hoy.replace(day=1)
    reservas_mes = reservas_base(operador, inicio_mes, hoy)
    ingresos_mes = reservas_mes.filter(estado__in=ESTADOS_PAGADOS).aggregate(total=Coalesce(Sum("total"), CERO))[
        "total"
    ]

    anio_inicio, mes_inicio = (hoy.year, hoy.month - 11) if hoy.month == 12 else (hoy.year - 1, hoy.month + 1)
    inicio_tendencia = date(anio_inicio, mes_inicio, 1)  # últimos 12 meses, incluido el actual
    tendencia = {
        (d["mes"].year, d["mes"].month): d
        for d in reservas_base(operador, inicio_tendencia, hoy)
        .annotate(mes=TruncMonth("creado"))
        .values("mes")
        .annotate(reservas=Count("id"), ingresos=Coalesce(Sum("total", filter=Q(estado__in=ESTADOS_PAGADOS)), CERO))
    }
    meses = []
    anio, mes = inicio_tendencia.year, inicio_tendencia.month
    while (anio, mes) <= (hoy.year, hoy.month):
        dato = tendencia.get((anio, mes), {})
        meses.append(
            {
                "mes": f"{MESES[mes - 1]} {anio}",
                "reservas": dato.get("reservas", 0),
                "ingresos": dato.get("ingresos", 0),
            }
        )
        anio, mes = (anio + 1, 1) if mes == 12 else (anio, mes + 1)

    paquetes = Paquete.objects.all() if operador is None else Paquete.objects.filter(operador=operador)
    salidas = SalidaPaquete.objects.filter(paquete__in=paquetes, activa=True, fecha_salida__gt=hoy)
    cupos = salidas.aggregate(
        totales=Coalesce(Sum("cupos_totales"), 0), disponibles=Coalesce(Sum("cupos_disponibles"), 0)
    )
    ocupacion = round(100 * (cupos["totales"] - cupos["disponibles"]) / cupos["totales"], 1) if cupos["totales"] else 0
    por_estado = {
        d["estado"]: d["total"]
        for d in reservas_base(operador, inicio_tendencia, hoy).values("estado").annotate(total=Count("id"))
    }
    top = reporte_paquetes_mas_vendidos(
        operador, {"fecha_desde": str(inicio_tendencia), "fecha_hasta": str(hoy), "limite": 5}
    )
    datos = {
        "reservas_mes": reservas_mes.count(),
        "ingresos_mes": ingresos_mes,
        "reservas_pendientes": reservas_base(operador, inicio_tendencia, hoy).filter(estado=Reserva.PENDIENTE).count(),
        "paquetes_publicados": paquetes.filter(estado=Paquete.PUBLICADO).count(),
        "ocupacion_proximas_salidas": ocupacion,
        "reservas_por_estado": [
            {"estado": etiqueta, "total": por_estado.get(codigo, 0)} for codigo, etiqueta in Reserva.ESTADOS
        ],
        "tendencia_mensual": meses,
        "top_paquetes": top["filas"],
    }
    if operador is None:
        datos["clientes_nuevos_mes"] = Usuario.objects.filter(
            rol__codigo=Rol.CLIENTE, date_joined__date__gte=inicio_mes
        ).count()
        datos["operadores_pendientes"] = Usuario.objects.filter(operador__aprobado=False, is_active=True).count()
    return datos
