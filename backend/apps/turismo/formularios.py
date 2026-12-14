"""Los dos instrumentos oficiales del proyecto, tal como están en los formatos Word:

- FRM-POR-MV-02: Formulario de recolección de información para el portafolio de servicios (bloques A-D).
- FT-TN-MV-01: Ficha técnica de diseño y estandarización de recorridos (secciones 1-6).

Cada formulario se lee como un solo documento (`leer_*`) y se guarda en una sola transacción
(`guardar_*`) repartiendo los datos en las tablas normalizadas del esquema turismo. Cada guardado
deja además un diligenciamiento del instrumento (quién elaboró, firmó y la fecha).
"""

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import (
    ArticulacionPotencial,
    BancoFotografico,
    CanalContacto,
    Corregimiento,
    CriterioSostenibilidad,
    Diligenciamiento,
    EjeTematico,
    EntidadEmergencia,
    Equipamiento,
    Estacion,
    EstadoDiligenciamiento,
    EstadoRecorrido,
    Instrumento,
    ItemAlistamiento,
    ModalidadRecorrido,
    MomentoDestacado,
    Municipio,
    NivelDificultad,
    NivelRiesgo,
    OfertaComplementaria,
    PerfilTalentoHumano,
    Persona,
    PrestadorRespaldo,
    PrestadorTuristico,
    PublicoObjetivo,
    Recorrido,
    RecorridoAlistamiento,
    RecorridoCaracterizacion,
    RecorridoCondicionComercial,
    RecorridoEjeTematico,
    RecorridoEntidadEmergencia,
    RecorridoEquipamiento,
    RecorridoPerfilTalento,
    RecorridoPrestadorAliado,
    RecorridoPublicoObjetivo,
    RecorridoRequisitoLegal,
    RecorridoRiesgo,
    RecorridoServicioIncluido,
    RecorridoSostenibilidad,
    RecorridoTemporada,
    RecorridoTipoAccesoVial,
    RecorridoUbicacion,
    RequisitoLegal,
    Riesgo,
    ServicioComplementario,
    ServicioIncluido,
    Tarifa,
    Temporada,
    TipoAccesoVial,
    TipoCanalContacto,
    TipoEntidadEmergencia,
    TipoEstacion,
    TipoFoto,
    TipoRespaldo,
    TipoTarifa,
    Vereda,
)

PORTAFOLIO = "FRM-POR-MV-02"
FICHA = "FT-TN-MV-01"
CANALES = ["WHATSAPP", "TELEFONO", "CORREO", "INSTAGRAM", "FACEBOOK", "SITIO_WEB"]


# ---------- Utilidades ----------
def opciones(modelo, **extra):
    return [
        {"codigo": o.codigo, "nombre": o.nombre, **{k: f(o) for k, f in extra.items()}}
        for o in modelo.objects.filter(esta_activo=True).order_by("id")
    ]


def catalogo(modelo, codigo):
    return modelo.objects.get(codigo=codigo)


def texto(valor):
    valor = (valor or "").strip() if isinstance(valor, str) else valor
    return valor if valor not in ("", None) else None


def persona_por_nombre(nombre, documento=None):
    """Reutiliza la persona (por documento o por nombre exacto) o la crea."""
    nombre = nombre.strip()
    if documento:
        persona, _ = Persona.objects.get_or_create(numero_documento=documento, defaults={"nombre_completo": nombre})
        if persona.nombre_completo != nombre:
            persona.nombre_completo = nombre
            persona.save(update_fields=["nombre_completo"])
        return persona
    return Persona.objects.filter(nombre_completo__iexact=nombre).first() or Persona.objects.create(
        nombre_completo=nombre
    )


def sincronizar(modelo, filtro, campo, elementos, extras=None):
    """Deja en la tabla N:M exactamente los elementos marcados (crea, actualiza y quita)."""
    extras = extras or {}
    actuales = {getattr(o, f"{campo}_id"): o for o in modelo.objects.filter(**filtro)}
    for elemento in elementos:
        datos = extras.get(elemento.id, {})
        if elemento.id in actuales:
            objeto = actuales.pop(elemento.id)
            cambios = {k: v for k, v in datos.items() if getattr(objeto, k) != v}
            if cambios:
                modelo.objects.filter(**filtro, **{campo: elemento}).update(**cambios)
        else:
            modelo.objects.create(**filtro, **{campo: elemento}, **datos)
    if actuales:
        modelo.objects.filter(**filtro, **{f"{campo}_id__in": list(actuales)}).delete()


def guardar_tarifas(recorrido, tipo_codigo, filas):
    """Reemplaza las tarifas de un tipo (rangos de visitantes) con las del formulario."""
    tipo = catalogo(TipoTarifa, tipo_codigo)
    Tarifa.objects.filter(recorrido=recorrido, tipo=tipo).delete()
    for fila in filas:
        Tarifa.objects.create(
            recorrido=recorrido,
            tipo=tipo,
            valor_cop=fila["valor"],
            visitantes_desde=fila.get("desde"),
            visitantes_hasta=fila.get("hasta"),
        )


def leer_tarifas(recorrido, tipo_codigo):
    hoy = timezone.localdate()
    consulta = (
        Tarifa.objects.filter(recorrido=recorrido, tipo__codigo=tipo_codigo, fecha_vigencia_desde__lte=hoy)
        .filter(Q(fecha_vigencia_hasta__isnull=True) | Q(fecha_vigencia_hasta__gte=hoy))
        .order_by("visitantes_desde")
    )
    return [{"desde": t.visitantes_desde, "hasta": t.visitantes_hasta, "valor": t.valor_cop} for t in consulta]


def actualizar_1a1(modelo, recorrido, datos):
    """Crea o actualiza la ficha 1:1 tocando solo los campos que trae este formulario."""
    objeto = modelo.objects.filter(recorrido=recorrido).first()
    if objeto is None:
        modelo.objects.create(recorrido=recorrido, **datos)
    else:
        for campo, valor in datos.items():
            setattr(objeto, campo, valor)
        objeto.save(update_fields=list(datos))


def registrar_diligenciamiento(codigo, prestador, recorrido, elabora, acepta, fecha):
    """Actualiza el diligenciamiento abierto del instrumento o crea uno nuevo (el validado no se toca)."""
    instrumento = Instrumento.objects.filter(codigo=codigo).order_by("-anio_vigencia", "-version").first()
    estado = catalogo(EstadoDiligenciamiento, "DILIGENCIADO" if acepta else "BORRADOR")
    datos = {
        "estado": estado,
        "fecha_diligenciamiento": fecha or timezone.localdate(),
        "persona_elabora": elabora,
        "acepta_declaracion_veracidad": acepta,
        "persona_firmante": elabora if acepta else None,
        "fecha_declaracion": (fecha or timezone.localdate()) if acepta else None,
    }
    abierto = (
        Diligenciamiento.objects.filter(instrumento=instrumento, prestador=prestador, recorrido=recorrido)
        .exclude(estado__codigo="VALIDADO")
        .order_by("-id")
        .first()
    )
    if abierto:
        for campo, valor in datos.items():
            setattr(abierto, campo, valor)
        abierto.save()
        return abierto
    return Diligenciamiento.objects.create(instrumento=instrumento, prestador=prestador, recorrido=recorrido, **datos)


def ultimo_diligenciamiento(codigo, recorrido=None, prestador=None):
    filtro = {"recorrido": recorrido} if recorrido else {"prestador": prestador, "recorrido__isnull": True}
    d = (
        Diligenciamiento.objects.filter(instrumento__codigo=codigo, **filtro)
        .select_related("estado", "persona_elabora", "persona_valida")
        .order_by("-id")
        .first()
    )
    if d is None:
        return None
    return {
        "id": d.id,
        "estado": d.estado.codigo,
        "estado_nombre": d.estado.nombre,
        "fecha": d.fecha_diligenciamiento,
        "elaborado_por": str(d.persona_elabora),
        "validado_por": str(d.persona_valida) if d.persona_valida else None,
        "fecha_validacion": d.fecha_validacion,
        "acepta_declaracion": d.acepta_declaracion_veracidad,
    }


# ---------- Opciones de los dos formularios (catálogos en una sola consulta) ----------
def opciones_formularios():
    return {
        "tipos_respaldo": opciones(TipoRespaldo),
        "servicios_incluidos": opciones(ServicioIncluido),
        "servicios_complementarios": opciones(ServicioComplementario),
        "tipos_foto": opciones(TipoFoto),
        "niveles_dificultad": opciones(NivelDificultad),
        "modalidades": opciones(ModalidadRecorrido),
        "ejes_tematicos": opciones(EjeTematico),
        "accesos_viales": opciones(TipoAccesoVial),
        "temporadas": opciones(Temporada),
        "publicos_objetivo": opciones(PublicoObjetivo),
        "perfiles_talento": opciones(PerfilTalentoHumano),
        "equipamientos": opciones(Equipamiento),
        "tipos_estacion": opciones(TipoEstacion),
        "niveles_riesgo": opciones(NivelRiesgo),
        "riesgos": [
            {
                "codigo": r.codigo,
                "nombre": r.nombre,
                "categoria": r.categoria.nombre,
                "medidas": r.medida_preventiva_sugerida,
                "protocolo": r.protocolo_reaccion_sugerido,
            }
            for r in Riesgo.objects.filter(esta_activo=True).select_related("categoria").order_by("id")
        ],
        "requisitos_legales": opciones(RequisitoLegal),
        "criterios_sostenibilidad": opciones(CriterioSostenibilidad),
        "items_alistamiento": opciones(ItemAlistamiento),
        "tipos_entidad_emergencia": opciones(TipoEntidadEmergencia),
        "municipios": [
            {"id": m.id, "nombre": m.nombre, "departamento": m.departamento.nombre}
            for m in Municipio.objects.select_related("departamento").order_by("nombre")
        ],
        "corregimientos": list(Corregimiento.objects.values("id", "nombre", "municipio_id")),
        "veredas": list(Vereda.objects.values("id", "nombre", "municipio_id", "corregimiento_id")),
        "prestadores": [
            {
                "id": p.id,
                "nombre": p.nombre_comercial,
                "rnt": p.numero_registro,
                "municipio": p.municipio.nombre,
                "vereda": p.vereda.nombre if p.vereda else None,
            }
            for p in PrestadorTuristico.objects.filter(esta_activo=True).select_related("municipio", "vereda")
        ],
        "recorridos": [
            {"id": r.id, "nombre": r.nombre_comercial, "prestador_lider": r.prestador_lider_id}
            for r in Recorrido.objects.order_by("nombre_comercial")
        ],
        "entidades_emergencia": [
            {"id": e.id, "nombre": e.nombre, "telefono": e.telefono, "tipo": e.tipo.codigo}
            for e in EntidadEmergencia.objects.select_related("tipo")
        ],
        "instrumentos": list(Instrumento.objects.values("codigo", "nombre", "version", "anio_vigencia")),
    }


# =====================================================================
# FRM-POR-MV-02 · Portafolio de experiencias y servicios
# =====================================================================
def leer_portafolio(prestador=None, recorrido=None):
    """Documento del formulario con lo que ya está guardado (vacío si es nuevo)."""
    if recorrido is not None:
        prestador = recorrido.prestador_lider
    datos = {"prestador_id": None, "recorrido_id": None, "fecha": timezone.localdate()}
    if prestador is not None:
        canales = {}
        for canal in prestador.canales.select_related("tipo").order_by("-es_principal", "id"):
            canales.setdefault(canal.tipo.codigo, canal.valor)
        respaldos = {
            r.tipo.codigo: {"marcado": True, "identificador": r.identificador}
            for r in prestador.respaldos.select_related("tipo")
        }
        datos.update(
            {
                "prestador_id": prestador.id,
                "numero_registro": prestador.numero_registro or "",
                "nombre_comercial": prestador.nombre_comercial,
                "representante_nombre": prestador.representante.nombre_completo,
                "representante_documento": prestador.representante.numero_documento or "",
                "cargo_representante": prestador.cargo_representante or "",
                "respaldos": respaldos,
                "canales": {codigo: canales.get(codigo, "") for codigo in CANALES},
                "municipio": prestador.municipio_id,
                "corregimiento": prestador.corregimiento_id,
                "vereda": prestador.vereda_id,
                "historia": prestador.historia_emprendimiento or "",
                "propuesta_valor": prestador.propuesta_valor or "",
                "ofertas": {o.servicio.codigo: o.detalle or "" for o in prestador.ofertas.select_related("servicio")},
                "tiene_logo": prestador.tiene_logo_alta_resolucion,
                "colores_marca": prestador.colores_marca or "",
                "fotos": {f.tipo_foto.codigo: f.cantidad_fotos for f in prestador.fotos.select_related("tipo_foto")},
                "autoriza_imagen": prestador.autoriza_uso_imagen,
            }
        )
    if recorrido is not None:
        carac = RecorridoCaracterizacion.objects.filter(recorrido=recorrido).select_related("nivel_dificultad").first()
        cond = RecorridoCondicionComercial.objects.filter(recorrido=recorrido).first()
        ubic = RecorridoUbicacion.objects.filter(recorrido=recorrido).first()
        especial = leer_tarifas(recorrido, "GRUPO_ESPECIAL")
        articulacion = recorrido.articulaciones.filter(prestador__isnull=True).first()
        datos.update(
            {
                "recorrido_id": recorrido.id,
                "recorrido_nombre": recorrido.nombre_comercial,
                "eslogan": recorrido.eslogan or "",
                "modalidad": recorrido.modalidad.codigo,
                "aliados": [a.prestador_id for a in recorrido.aliados.all()],
                "descripcion": recorrido.descripcion_experiencia or "",
                "momentos": [m.descripcion for m in recorrido.momentos.order_by("numero_orden")],
                "duracion_minutos": carac.duracion_minutos if carac else None,
                "nivel_dificultad": carac.nivel_dificultad.codigo if carac and carac.nivel_dificultad else "",
                "hora_inicio": carac.hora_inicio_recomendada if carac else None,
                "hora_fin": carac.hora_fin_recomendada if carac else None,
                "grupo_min": carac.cantidad_minima_visitantes if carac else None,
                "grupo_max": carac.cantidad_maxima_visitantes if carac else None,
                "punto_encuentro": ubic.punto_encuentro if ubic else "",
                "servicios_incluidos": {
                    s.servicio_incluido.codigo: s.detalle or ""
                    for s in recorrido.servicios_incluidos.select_related("servicio_incluido")
                },
                "no_incluye": cond.servicios_no_incluidos if cond else "",
                "recomendaciones": cond.recomendaciones_visitante if cond else "",
                "tarifas_persona": leer_tarifas(recorrido, "PUBLICO_POR_PERSONA"),
                "tarifa_grupo_especial": especial[0]["valor"] if especial else None,
                "grupo_especial_desde": especial[0]["desde"] if especial else None,
                "porcentaje_anticipo": cond.porcentaje_anticipo if cond else None,
                "dias_anticipacion": cond.dias_anticipacion_reserva if cond else None,
                "politica_reserva": cond.politica_reserva_cancelacion if cond else "",
                "articulacion": articulacion.descripcion if articulacion else "",
                "diligenciamiento": ultimo_diligenciamiento(PORTAFOLIO, recorrido=recorrido),
            }
        )
    elif prestador is not None:
        datos["diligenciamiento"] = ultimo_diligenciamiento(PORTAFOLIO, prestador=prestador)
    return datos


@transaction.atomic
def guardar_portafolio(d, usuario=None):
    """Guarda los bloques A-D. `d` ya viene validado por PortafolioSerializer."""
    # ---- Bloque A: identidad del PST ----
    prestador = d.get("prestador")
    representante = persona_por_nombre(d["representante_nombre"], texto(d.get("representante_documento")))
    campos = {
        "numero_registro": texto(d.get("numero_registro")),
        "nombre_comercial": d["nombre_comercial"].strip(),
        "representante": representante,
        "cargo_representante": texto(d.get("cargo_representante")),
        "municipio": d["municipio"],
        "corregimiento": d.get("corregimiento"),
        "vereda": d.get("vereda"),
        "historia_emprendimiento": texto(d.get("historia")),
        "propuesta_valor": texto(d.get("propuesta_valor")),
        "tiene_logo_alta_resolucion": d.get("tiene_logo", False),
        "colores_marca": texto(d.get("colores_marca")),
        "autoriza_uso_imagen": d.get("autoriza_imagen", False),
    }
    if prestador is None:
        prestador = PrestadorTuristico.objects.create(**campos)
    else:
        for campo, valor in campos.items():
            setattr(prestador, campo, valor)
        prestador.save()

    respaldos = {c: v for c, v in d.get("respaldos", {}).items() if v.get("marcado")}
    sincronizar(
        PrestadorRespaldo,
        {"prestador": prestador},
        "tipo",
        list(TipoRespaldo.objects.filter(codigo__in=respaldos)),
        {
            t.id: {"identificador": texto(respaldos[t.codigo].get("identificador")) or "Sí"}
            for t in TipoRespaldo.objects.filter(codigo__in=respaldos)
        },
    )

    # Canales: un valor por tipo; el primero que exista entre WhatsApp, teléfono y correo es el principal.
    canales = {c: texto(v) for c, v in d.get("canales", {}).items()}
    principal = next((c for c in ["WHATSAPP", "TELEFONO", "CORREO"] if canales.get(c)), None)
    CanalContacto.objects.filter(prestador=prestador).update(es_principal=False)
    for tipo in TipoCanalContacto.objects.filter(codigo__in=CANALES):
        valor = canales.get(tipo.codigo)
        existentes = CanalContacto.objects.filter(prestador=prestador, tipo=tipo)
        if not valor:
            if tipo.codigo in canales:
                existentes.delete()
            continue
        existentes.exclude(valor=valor).delete()
        canal, _ = CanalContacto.objects.get_or_create(prestador=prestador, tipo=tipo, valor=valor)
        if tipo.codigo == principal:
            CanalContacto.objects.filter(pk=canal.pk).update(es_principal=True)

    # ---- Bloque C (prestador): servicios complementarios ----
    ofertas = d.get("ofertas", {})
    elegidos = list(ServicioComplementario.objects.filter(codigo__in=ofertas))
    sincronizar(
        OfertaComplementaria,
        {"prestador": prestador},
        "servicio",
        elegidos,
        {s.id: {"detalle": texto(ofertas[s.codigo])} for s in elegidos},
    )

    # ---- Bloque D (prestador): banco fotográfico ----
    fotos = {c: n for c, n in d.get("fotos", {}).items() if n is not None}
    tipos_foto = list(TipoFoto.objects.filter(codigo__in=fotos))
    sincronizar(
        BancoFotografico,
        {"prestador": prestador},
        "tipo_foto",
        tipos_foto,
        {t.id: {"cantidad_fotos": fotos[t.codigo]} for t in tipos_foto},
    )

    # ---- Bloque B: el recorrido para el catálogo ----
    recorrido = d.get("recorrido")
    if d.get("recorrido_nombre"):
        modalidad = catalogo(ModalidadRecorrido, d["modalidad"])
        campos = {
            "nombre_comercial": d["recorrido_nombre"].strip(),
            "eslogan": texto(d.get("eslogan")),
            "modalidad": modalidad,
            "prestador_lider": prestador,
            "descripcion_experiencia": texto(d.get("descripcion")),
        }
        if recorrido is None:
            recorrido = Recorrido.objects.create(estado=catalogo(EstadoRecorrido, "BORRADOR"), **campos)
        else:
            for campo, valor in campos.items():
                setattr(recorrido, campo, valor)
            recorrido.save()

        aliados = list(PrestadorTuristico.objects.filter(id__in=d.get("aliados", [])))
        sincronizar(
            RecorridoPrestadorAliado,
            {"recorrido": recorrido},
            "prestador",
            aliados if modalidad.codigo == "ARTICULADO" else [],
        )

        MomentoDestacado.objects.filter(recorrido=recorrido).delete()
        for orden, momento in enumerate([m for m in d.get("momentos", []) if texto(m)], start=1):
            MomentoDestacado.objects.create(recorrido=recorrido, numero_orden=orden, descripcion=momento.strip())

        nivel = d.get("nivel_dificultad")
        actualizar_1a1(
            RecorridoCaracterizacion,
            recorrido,
            {
                "duracion_minutos": d.get("duracion_minutos"),
                "nivel_dificultad": catalogo(NivelDificultad, nivel) if nivel else None,
                "hora_inicio_recomendada": d.get("hora_inicio"),
                "hora_fin_recomendada": d.get("hora_fin"),
                "cantidad_minima_visitantes": d.get("grupo_min"),
                "cantidad_maxima_visitantes": d.get("grupo_max"),
            },
        )
        actualizar_1a1(RecorridoUbicacion, recorrido, {"punto_encuentro": texto(d.get("punto_encuentro"))})

        incluidos = d.get("servicios_incluidos", {})
        servicios = list(ServicioIncluido.objects.filter(codigo__in=incluidos))
        sincronizar(
            RecorridoServicioIncluido,
            {"recorrido": recorrido},
            "servicio_incluido",
            servicios,
            {s.id: {"detalle": texto(incluidos[s.codigo])} for s in servicios},
        )

        actualizar_1a1(
            RecorridoCondicionComercial,
            recorrido,
            {
                "servicios_no_incluidos": texto(d.get("no_incluye")),
                "recomendaciones_visitante": texto(d.get("recomendaciones")),
                "porcentaje_anticipo": d.get("porcentaje_anticipo"),
                "dias_anticipacion_reserva": d.get("dias_anticipacion"),
                "politica_reserva_cancelacion": texto(d.get("politica_reserva")),
            },
        )
        guardar_tarifas(recorrido, "PUBLICO_POR_PERSONA", d.get("tarifas_persona", []))
        especial = d.get("tarifa_grupo_especial")
        guardar_tarifas(
            recorrido,
            "GRUPO_ESPECIAL",
            [] if especial is None else [{"valor": especial, "desde": d.get("grupo_especial_desde"), "hasta": None}],
        )

        # Bloque C (recorrido): articulación con otros servicios del territorio (texto libre).
        ArticulacionPotencial.objects.filter(recorrido=recorrido, prestador__isnull=True).delete()
        if texto(d.get("articulacion")):
            ArticulacionPotencial.objects.create(recorrido=recorrido, descripcion=d["articulacion"].strip()[:300])

    # ---- Bloque D: declaración de veracidad y firma ----
    firmante = persona_por_nombre(d.get("firmante_nombre") or representante.nombre_completo)
    diligenciamiento = registrar_diligenciamiento(
        PORTAFOLIO, prestador, recorrido, firmante, d.get("acepta_declaracion", False), d.get("fecha")
    )
    return {
        "prestador_id": prestador.id,
        "recorrido_id": recorrido.id if recorrido else None,
        "diligenciamiento_id": diligenciamiento.id,
        "estado": diligenciamiento.estado.codigo,
    }


# =====================================================================
# FT-TN-MV-01 · Ficha técnica de diseño y estandarización de recorridos
# =====================================================================
def leer_ficha(recorrido=None):
    if recorrido is None:
        return {"recorrido_id": None, "fecha": timezone.localdate(), "ecosistema_sector": "Madrevieja Videles"}
    carac = RecorridoCaracterizacion.objects.filter(recorrido=recorrido).first()
    cond = RecorridoCondicionComercial.objects.filter(recorrido=recorrido).first()
    ubic = RecorridoUbicacion.objects.filter(recorrido=recorrido).first()
    neta = leer_tarifas(recorrido, "NETA_OPERADOR")

    def c(campo):
        return getattr(carac, campo) if carac else None

    return {
        "recorrido_id": recorrido.id,
        "fecha": timezone.localdate(),
        # 1
        "nombre_comercial": recorrido.nombre_comercial,
        "ejes": {
            e.eje_tematico.codigo: e.detalle or "" for e in recorrido.ejes_tematicos.select_related("eje_tematico")
        },
        "modalidad": recorrido.modalidad.codigo,
        "prestador_lider": recorrido.prestador_lider_id,
        "aliados": [
            {"prestador": a.prestador_id, "rol_servicio": a.rol_servicio or ""} for a in recorrido.aliados.all()
        ],
        "ecosistema_sector": ubic.ecosistema_sector if ubic else "Madrevieja Videles",
        "punto_inicio": ubic.punto_inicio if ubic else "",
        "punto_finalizacion": ubic.punto_finalizacion if ubic else "",
        "latitud": ubic.latitud_inicio if ubic else None,
        "longitud": ubic.longitud_inicio if ubic else None,
        "accesos": [a.tipo_acceso_vial.codigo for a in recorrido.accesos_viales.select_related("tipo_acceso_vial")],
        # 2
        "duracion_minutos": c("duracion_minutos"),
        "distancia_km": c("distancia_km"),
        "altitud_minima": c("altitud_minima_msnm"),
        "altitud_maxima": c("altitud_maxima_msnm"),
        "desnivel": c("desnivel_m"),
        "nivel_dificultad": carac.nivel_dificultad.codigo if carac and carac.nivel_dificultad else "",
        "grupo_min": c("cantidad_minima_visitantes"),
        "grupo_max": c("cantidad_maxima_visitantes"),
        "visitantes_por_guia": c("visitantes_por_guia"),
        "hora_inicio": c("hora_inicio_recomendada"),
        "hora_fin": c("hora_fin_recomendada"),
        "temporadas": [t.temporada.codigo for t in recorrido.temporadas.select_related("temporada")],
        "publicos": [p.publico_objetivo.codigo for p in recorrido.publicos_objetivo.select_related("publico_objetivo")],
        "edad_minima": c("edad_minima_anios"),
        "restricciones_medicas": c("restricciones_medicas") or "",
        "accesibilidad": c("accesibilidad_universal") or "",
        # 3
        "relato_central": recorrido.relato_central or "",
        "estaciones": [
            {
                "numero_orden": e.numero_orden,
                "tipo": e.tipo.codigo,
                "nombre": e.nombre,
                "minuto_inicio": e.minuto_inicio,
                "minuto_fin": e.minuto_fin,
                "sector_lugar": e.sector_lugar or "",
                "recurso_focal": e.recurso_focal or "",
                "tema_guion": e.tema_guion or "",
                "tecnica_interpretativa": e.tecnica_interpretativa or "",
                "prestador_responsable": e.prestador_responsable_id,
                "apoyo_didactico": e.apoyo_didactico or "",
            }
            for e in recorrido.estaciones.select_related("tipo").order_by("numero_orden")
        ],
        # 4
        "talento": {t.perfil.codigo: t.cantidad_personas for t in recorrido.talento_humano.select_related("perfil")},
        "equipamiento": {
            e.equipamiento.codigo: e.detalle or "" for e in recorrido.equipamiento.select_related("equipamiento")
        },
        "indumentaria": c("indumentaria_obligatoria") or "",
        "servicios_incluidos": {
            s.servicio_incluido.codigo: s.detalle or ""
            for s in recorrido.servicios_incluidos.select_related("servicio_incluido")
        },
        "no_incluye": cond.servicios_no_incluidos if cond else "",
        # 5
        "riesgos": {
            r.riesgo.codigo: {
                "nivel": r.nivel.codigo,
                "medidas": r.medidas_preventivas or "",
                "protocolo": r.protocolo_reaccion or "",
            }
            for r in recorrido.riesgos.select_related("riesgo", "nivel")
        },
        "requisitos": [
            r.requisito.codigo
            for r in recorrido.requisitos_legales.filter(esta_cumplido=True).select_related("requisito")
        ],
        "emergencias": {
            e.entidad.tipo.codigo: {
                "nombre": e.entidad.nombre,
                "telefono": e.entidad.telefono or "",
                "tiempo_traslado": e.tiempo_traslado_minutos,
            }
            for e in recorrido.entidades_emergencia.select_related("entidad__tipo")
        },
        "sostenibilidad": {
            s.criterio.codigo: s.detalle or ""
            for s in recorrido.sostenibilidad.filter(esta_cumplido=True).select_related("criterio")
        },
        # 6
        "tarifas_persona": leer_tarifas(recorrido, "PUBLICO_POR_PERSONA"),
        "tarifa_neta": neta[0]["valor"] if neta else None,
        "comision_aliados": cond.porcentaje_comision_aliados if cond else None,
        "porcentaje_anticipo": cond.porcentaje_anticipo if cond else None,
        "dias_anticipacion": cond.dias_anticipacion_reserva if cond else None,
        "reprogramacion_clima": cond.permite_reprogramacion_clima if cond else None,
        "alistamiento": [
            a.item.codigo for a in recorrido.alistamiento.filter(esta_cumplido=True).select_related("item")
        ],
        "diligenciamiento": ultimo_diligenciamiento(FICHA, recorrido=recorrido),
    }


@transaction.atomic
def guardar_ficha(d, usuario=None):
    """Guarda las secciones 1-6. `d` ya viene validado por FichaTecnicaSerializer."""
    lider = d["prestador_lider"]
    modalidad = catalogo(ModalidadRecorrido, d["modalidad"])
    recorrido = d.get("recorrido")
    campos = {
        "nombre_comercial": d["nombre_comercial"].strip(),
        "modalidad": modalidad,
        "prestador_lider": lider,
        "relato_central": texto(d.get("relato_central")),
    }
    if recorrido is None:
        recorrido = Recorrido.objects.create(estado=catalogo(EstadoRecorrido, "BORRADOR"), **campos)
    else:
        for campo, valor in campos.items():
            setattr(recorrido, campo, valor)
        recorrido.save()
    filtro = {"recorrido": recorrido}

    # 1. Identificación, articulación y ubicación
    ejes = d.get("ejes", {})
    elegidos = list(EjeTematico.objects.filter(codigo__in=ejes))
    sincronizar(
        RecorridoEjeTematico,
        filtro,
        "eje_tematico",
        elegidos,
        {e.id: {"detalle": texto(ejes[e.codigo])} for e in elegidos},
    )
    aliados = {a["prestador"].id: texto(a.get("rol_servicio")) for a in d.get("aliados", [])}
    if modalidad.codigo != "ARTICULADO":
        aliados = {}
    sincronizar(
        RecorridoPrestadorAliado,
        filtro,
        "prestador",
        list(PrestadorTuristico.objects.filter(id__in=aliados)),
        {i: {"rol_servicio": rol} for i, rol in aliados.items()},
    )
    actualizar_1a1(
        RecorridoUbicacion,
        recorrido,
        {
            "ecosistema_sector": texto(d.get("ecosistema_sector")) or "Madrevieja Videles",
            "punto_inicio": texto(d.get("punto_inicio")),
            "punto_finalizacion": texto(d.get("punto_finalizacion")),
            "latitud_inicio": d.get("latitud"),
            "longitud_inicio": d.get("longitud"),
        },
    )
    sincronizar(
        RecorridoTipoAccesoVial,
        filtro,
        "tipo_acceso_vial",
        list(TipoAccesoVial.objects.filter(codigo__in=d.get("accesos", []))),
    )

    # 2. Caracterización técnica y capacidad de carga
    nivel = d.get("nivel_dificultad")
    actualizar_1a1(
        RecorridoCaracterizacion,
        recorrido,
        {
            "duracion_minutos": d.get("duracion_minutos"),
            "distancia_km": d.get("distancia_km"),
            "altitud_minima_msnm": d.get("altitud_minima"),
            "altitud_maxima_msnm": d.get("altitud_maxima"),
            "desnivel_m": d.get("desnivel"),
            "nivel_dificultad": catalogo(NivelDificultad, nivel) if nivel else None,
            "cantidad_minima_visitantes": d.get("grupo_min"),
            "cantidad_maxima_visitantes": d.get("grupo_max"),
            "visitantes_por_guia": d.get("visitantes_por_guia"),
            "hora_inicio_recomendada": d.get("hora_inicio"),
            "hora_fin_recomendada": d.get("hora_fin"),
            "edad_minima_anios": d.get("edad_minima"),
            "restricciones_medicas": texto(d.get("restricciones_medicas")),
            "accesibilidad_universal": texto(d.get("accesibilidad")),
            "indumentaria_obligatoria": texto(d.get("indumentaria")),
        },
    )
    sincronizar(
        RecorridoTemporada, filtro, "temporada", list(Temporada.objects.filter(codigo__in=d.get("temporadas", [])))
    )
    sincronizar(
        RecorridoPublicoObjetivo,
        filtro,
        "publico_objetivo",
        list(PublicoObjetivo.objects.filter(codigo__in=d.get("publicos", []))),
    )

    # 3. Estructura vivencial: estaciones del guion (se reemplazan en orden)
    Estacion.objects.filter(recorrido=recorrido).delete()
    tipos = {t.codigo: t for t in TipoEstacion.objects.all()}
    for e in d.get("estaciones", []):
        Estacion.objects.create(
            recorrido=recorrido,
            tipo=tipos[e["tipo"]],
            numero_orden=e["numero_orden"],
            nombre=e["nombre"].strip(),
            minuto_inicio=e.get("minuto_inicio"),
            minuto_fin=e.get("minuto_fin"),
            sector_lugar=texto(e.get("sector_lugar")),
            recurso_focal=texto(e.get("recurso_focal")),
            tema_guion=texto(e.get("tema_guion")),
            tecnica_interpretativa=texto(e.get("tecnica_interpretativa")),
            prestador_responsable=e.get("prestador_responsable"),
            apoyo_didactico=texto(e.get("apoyo_didactico")),
        )

    # 4. Logística, equipamiento y talento humano
    talento = d.get("talento", {})
    perfiles = list(PerfilTalentoHumano.objects.filter(codigo__in=talento))
    sincronizar(
        RecorridoPerfilTalento,
        filtro,
        "perfil",
        perfiles,
        {p.id: {"cantidad_personas": talento[p.codigo]} for p in perfiles},
    )
    equipo = d.get("equipamiento", {})
    equipos = list(Equipamiento.objects.filter(codigo__in=equipo))
    sincronizar(
        RecorridoEquipamiento,
        filtro,
        "equipamiento",
        equipos,
        {e.id: {"detalle": texto(equipo[e.codigo])} for e in equipos},
    )
    incluidos = d.get("servicios_incluidos", {})
    servicios = list(ServicioIncluido.objects.filter(codigo__in=incluidos))
    sincronizar(
        RecorridoServicioIncluido,
        filtro,
        "servicio_incluido",
        servicios,
        {s.id: {"detalle": texto(incluidos[s.codigo])} for s in servicios},
    )

    # 5. Gestión del riesgo, seguridad y sostenibilidad
    riesgos = d.get("riesgos", {})
    catalogo_riesgos = list(Riesgo.objects.filter(codigo__in=riesgos))
    niveles = {n.codigo: n for n in NivelRiesgo.objects.all()}
    sincronizar(
        RecorridoRiesgo,
        filtro,
        "riesgo",
        catalogo_riesgos,
        {
            r.id: {
                "nivel": niveles[riesgos[r.codigo]["nivel"]],
                "medidas_preventivas": texto(riesgos[r.codigo].get("medidas")),
                "protocolo_reaccion": texto(riesgos[r.codigo].get("protocolo")),
            }
            for r in catalogo_riesgos
        },
    )
    cumplidos = set(d.get("requisitos", []))
    requisitos = list(RequisitoLegal.objects.filter(esta_activo=True))
    sincronizar(
        RecorridoRequisitoLegal,
        filtro,
        "requisito",
        requisitos,
        {r.id: {"esta_cumplido": r.codigo in cumplidos} for r in requisitos},
    )

    entidades = []
    traslados = {}
    for tipo_codigo, e in d.get("emergencias", {}).items():
        if not texto(e.get("nombre")):
            continue
        tipo = catalogo(TipoEntidadEmergencia, tipo_codigo)
        entidad = EntidadEmergencia.objects.filter(tipo=tipo, nombre__iexact=e["nombre"].strip()).first()
        if entidad is None:
            entidad = EntidadEmergencia.objects.create(
                tipo=tipo, nombre=e["nombre"].strip(), telefono=texto(e.get("telefono")), municipio=lider.municipio
            )
        elif texto(e.get("telefono")) and entidad.telefono != e["telefono"].strip():
            entidad.telefono = e["telefono"].strip()
            entidad.save(update_fields=["telefono"])
        entidades.append(entidad)
        traslados[entidad.id] = {"tiempo_traslado_minutos": e.get("tiempo_traslado")}
    sincronizar(RecorridoEntidadEmergencia, filtro, "entidad", entidades, traslados)

    criterios = d.get("sostenibilidad", {})
    elegidos = list(CriterioSostenibilidad.objects.filter(codigo__in=criterios))
    sincronizar(
        RecorridoSostenibilidad,
        filtro,
        "criterio",
        elegidos,
        {c.id: {"esta_cumplido": True, "detalle": texto(criterios[c.codigo])} for c in elegidos},
    )

    # 6. Costos, tarifas y validación del producto
    guardar_tarifas(recorrido, "PUBLICO_POR_PERSONA", d.get("tarifas_persona", []))
    neta = d.get("tarifa_neta")
    guardar_tarifas(recorrido, "NETA_OPERADOR", [] if neta is None else [{"valor": neta}])
    actualizar_1a1(
        RecorridoCondicionComercial,
        recorrido,
        {
            "servicios_no_incluidos": texto(d.get("no_incluye")),
            "porcentaje_anticipo": d.get("porcentaje_anticipo"),
            "dias_anticipacion_reserva": d.get("dias_anticipacion"),
            "permite_reprogramacion_clima": bool(d.get("reprogramacion_clima")),
            "porcentaje_comision_aliados": d.get("comision_aliados"),
        },
    )
    hechos = set(d.get("alistamiento", []))
    items = list(ItemAlistamiento.objects.filter(esta_activo=True))
    anteriores = {a.item_id: a.fecha_cumplimiento for a in RecorridoAlistamiento.objects.filter(**filtro)}
    sincronizar(
        RecorridoAlistamiento,
        filtro,
        "item",
        items,
        {
            i.id: {
                "esta_cumplido": i.codigo in hechos,
                "fecha_cumplimiento": (anteriores.get(i.id) or timezone.localdate()) if i.codigo in hechos else None,
            }
            for i in items
        },
    )

    elabora = persona_por_nombre(d["elaborado_por"])
    diligenciamiento = registrar_diligenciamiento(FICHA, lider, recorrido, elabora, True, d.get("fecha"))
    return {
        "prestador_id": lider.id,
        "recorrido_id": recorrido.id,
        "diligenciamiento_id": diligenciamiento.id,
        "estado": diligenciamiento.estado.codigo,
    }
