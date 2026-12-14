"""
Motor del chatbot por reglas: entiende intenciones por palabras clave (sin tildes ni mayúsculas),
detecta destinos y paquetes mencionados, responde con datos en vivo de la base de datos y
ofrece contacto por WhatsApp con el operador.
"""

import re
import unicodedata

from django.conf import settings

from apps.comun.utils import enlace_whatsapp, formato_cop
from apps.destinos.models import Destino
from apps.ofertas.models import Oferta
from apps.paquetes.models import Paquete
from apps.seguros.models import Seguro

from .models import PreguntaFrecuente

SUGERENCIAS = ["Ver destinos", "Ofertas vigentes", "Paquetes y precios", "¿Cómo reservo?", "Hablar con un asesor"]

INTENCIONES = {
    "asesor": {
        "asesor",
        "asesora",
        "humano",
        "whatsapp",
        "contacto",
        "contactar",
        "llamar",
        "agente",
        "persona",
        "comunicarme",
        "hablar",
    },
    "ofertas": {
        "oferta",
        "ofertas",
        "promocion",
        "promociones",
        "descuento",
        "descuentos",
        "promo",
        "rebaja",
        "rebajas",
    },
    "seguros": {"seguro", "seguros", "asistencia", "cobertura", "asegurar"},
    "reservar": {
        "reservar",
        "reserva",
        "reservas",
        "reservo",
        "reservamos",
        "reservacion",
        "apartar",
        "comprar",
        "compro",
        "pagar",
        "pago",
        "pagos",
    },
    "precios": {
        "precio",
        "precios",
        "cuesta",
        "cuestan",
        "vale",
        "valor",
        "costo",
        "costos",
        "tarifa",
        "tarifas",
        "barato",
        "baratos",
        "economico",
        "economicos",
    },
    "paquetes": {
        "paquete",
        "paquetes",
        "plan",
        "planes",
        "tour",
        "tours",
        "viaje",
        "viajes",
        "excursion",
        "excursiones",
    },
    "destinos": {"destino", "destinos", "lugar", "lugares", "conocer", "visitar", "sitios", "ir"},
    "saludo": {"hola", "buenas", "buenos", "saludos", "hey", "holi", "buen"},
    "despedida": {"gracias", "chao", "adios", "bye", "hasta"},
}
# Raíces para reconocer otras formas de la palabra (reservé, ofertica, descuentico...)
RAICES = {
    "reservar": ("reserv",),
    "ofertas": ("ofert", "descuent", "promoc"),
    "paquetes": ("paquet",),
    "destinos": ("destin",),
}

PALABRAS_VACIAS = {
    "de",
    "la",
    "el",
    "los",
    "las",
    "un",
    "una",
    "unos",
    "unas",
    "en",
    "y",
    "o",
    "que",
    "por",
    "para",
    "con",
    "del",
    "al",
    "me",
    "mi",
    "mis",
    "quiero",
    "como",
    "cual",
    "cuales",
    "hay",
    "es",
    "son",
    "tienen",
    "tiene",
    "sobre",
    "informacion",
    "info",
    "se",
    "lo",
    "le",
    "su",
    "sus",
    "mas",
    "muy",
    "puedo",
    "saber",
    "favor",
    "porfa",
    "a",
}


def normalizar(texto):
    texto = unicodedata.normalize("NFD", (texto or "").lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", texto)).strip()


def palabras(texto):
    return {p for p in normalizar(texto).split() if p not in PALABRAS_VACIAS and len(p) > 2}


def tarjeta_paquete(paquete):
    imagen = paquete.imagen_principal
    precio_final = paquete.precio_final()
    return {
        "tipo": "paquete",
        "id": paquete.id,
        "titulo": paquete.nombre,
        "subtitulo": f"{paquete.duracion_dias} días / {paquete.noches} noches · {paquete.operador.razon_social}",
        "precio": paquete.precio_persona,
        "precio_final": precio_final,
        "imagen": (imagen.url_externa or (imagen.imagen.url if imagen.imagen else None)) if imagen else None,
        "ruta": f"/paquetes/{paquete.id}",
    }


def tarjeta_destino(destino):
    imagen = destino.imagen_principal
    return {
        "tipo": "destino",
        "id": destino.id,
        "titulo": destino.nombre,
        "subtitulo": f"{destino.ciudad}, {destino.departamento}",
        "precio": None,
        "precio_final": None,
        "imagen": (imagen.url_externa or (imagen.imagen.url if imagen.imagen else None)) if imagen else None,
        "ruta": f"/destinos/{destino.id}",
    }


def paquetes_publicados():
    return (
        Paquete.objects.filter(estado=Paquete.PUBLICADO, operador__aprobado=True)
        .select_related("operador")
        .prefetch_related("imagenes")
    )


def respuesta(texto, intencion, tarjetas=None, whatsapp=None, sugerencias=None):
    return {
        "respuesta": texto,
        "intencion": intencion,
        "tarjetas": tarjetas or [],
        "whatsapp_url": whatsapp,
        "sugerencias": SUGERENCIAS if sugerencias is None else sugerencias,
    }


def buscar_faq(texto_normalizado, tokens):
    mejor, mejor_puntaje = None, 0
    for faq in PreguntaFrecuente.objects.filter(activa=True):
        claves = [normalizar(c) for c in faq.palabras_clave.split(",") if c.strip()]
        puntaje = 2 * sum(1 for clave in claves if clave and clave in texto_normalizado)
        puntaje += len(tokens & palabras(faq.pregunta))
        if puntaje > mejor_puntaje:
            mejor, mejor_puntaje = faq, puntaje
    return mejor, mejor_puntaje


def detectar_destinos(texto_normalizado):
    encontrados = []
    for destino in Destino.objects.filter(activo=True).prefetch_related("imagenes"):
        nombres = {normalizar(destino.nombre), normalizar(destino.ciudad), normalizar(destino.departamento)}
        if any(nombre and re.search(rf"\b{re.escape(nombre)}\b", texto_normalizado) for nombre in nombres):
            encontrados.append(destino)
    return encontrados


def detectar_paquete(tokens):
    mejor, mejor_puntaje = None, 0
    for paquete in paquetes_publicados():
        significativas = {p for p in palabras(paquete.nombre) if len(p) > 3}
        puntaje = len(tokens & significativas)
        if puntaje > mejor_puntaje:
            mejor, mejor_puntaje = paquete, puntaje
    return mejor if mejor_puntaje >= 2 else None


def responder(mensaje):
    texto = normalizar(mensaje)
    tokens = palabras(mensaje)
    todas = set(texto.split())
    intenciones = {
        nombre
        for nombre, claves in INTENCIONES.items()
        if todas & claves or any(p.startswith(RAICES.get(nombre, ("\0",))) for p in todas)
    }

    if not texto:
        return respuesta("¡Hola! Soy el asistente de SIGOT. ¿En qué te puedo ayudar?", "menu")

    if "asesor" in intenciones:
        paquete = detectar_paquete(tokens)
        numero = paquete.operador.whatsapp if paquete else ""
        enlace = enlace_whatsapp(numero, f"Hola, necesito información{' sobre ' + paquete.nombre if paquete else ''}.")
        if not enlace:
            return respuesta(
                "En este momento no hay un número de WhatsApp configurado. Escríbenos desde el formulario de contacto.",
                "asesor",
            )
        return respuesta(
            "¡Claro! Un asesor te atenderá por WhatsApp. Pulsa el botón para iniciar la conversación.",
            "asesor",
            whatsapp=enlace,
        )

    faq, puntaje = buscar_faq(texto, tokens)
    if faq and puntaje >= 3:
        return respuesta(faq.respuesta, "faq")

    paquete = detectar_paquete(tokens)
    if paquete:
        salidas = [s for s in paquete.salidas_futuras() if s.cupos_disponibles > 0]
        proxima = (
            f" Próxima salida: {salidas[0].fecha_salida:%d/%m/%Y} ({salidas[0].cupos_disponibles} cupos)."
            if salidas
            else ""
        )
        texto_respuesta = (
            f"{paquete.nombre}: {paquete.duracion_dias} días / {paquete.noches} noches desde "
            f"{formato_cop(paquete.precio_final())} por persona.{proxima}"
        )
        enlace = enlace_whatsapp(paquete.operador.whatsapp, f"Hola, me interesa el paquete {paquete.nombre}.")
        return respuesta(texto_respuesta, "paquete", [tarjeta_paquete(paquete)], enlace)

    destinos = detectar_destinos(texto)
    if destinos:
        destino = destinos[0]
        paquetes = list(paquetes_publicados().filter(destinos=destino).distinct()[:4])
        if paquetes:
            desde = min(p.precio_final() for p in paquetes)
            texto_respuesta = (
                f"{destino.nombre} ({destino.ciudad}, {destino.departamento}): {destino.descripcion_corta} "
                f"Tenemos {len(paquetes)} paquete(s) desde {formato_cop(desde)} por persona."
            )
        else:
            texto_respuesta = (
                f"{destino.nombre}: {destino.descripcion_corta} Por ahora no hay paquetes publicados para este destino."
            )
        tarjetas = [tarjeta_destino(destino)] + [tarjeta_paquete(p) for p in paquetes]
        return respuesta(texto_respuesta, "destino", tarjetas)

    if "ofertas" in intenciones:
        ofertas = Oferta.objects.vigentes().prefetch_related("paquetes")
        paquetes = []
        for oferta in ofertas:
            paquetes += [p for p in oferta.paquetes.all() if p.esta_publicado and p not in paquetes]
        if not paquetes:
            return respuesta(
                "En este momento no tenemos ofertas vigentes, pero revisa nuestros paquetes destacados.", "ofertas"
            )
        lineas = [f"• {o.titulo} ({o.etiqueta}) hasta el {o.fecha_fin:%d/%m/%Y}" for o in ofertas[:5]]
        return respuesta(
            "Estas son las ofertas vigentes:\n" + "\n".join(lineas),
            "ofertas",
            [tarjeta_paquete(p) for p in paquetes[:4]],
        )

    if "seguros" in intenciones:
        seguros = Seguro.objects.filter(activo=True)[:5]
        lineas = [
            f"• {s.nombre} ({s.aseguradora}): {formato_cop(s.costo)} {s.get_tipo_cobro_display().lower()}"
            for s in seguros
        ]
        return respuesta("Puedes agregar un seguro a cada viajero al reservar:\n" + "\n".join(lineas), "seguros")

    if "precios" in intenciones or "paquetes" in intenciones:
        paquetes = sorted(paquetes_publicados()[:30], key=lambda p: p.precio_final())[:4]
        if not paquetes:
            return respuesta("Aún no hay paquetes publicados. ¡Vuelve pronto!", "paquetes")
        return respuesta(
            "Estos son algunos de nuestros paquetes con mejor precio. "
            "Cuéntame a qué destino quieres ir y te muestro más opciones.",
            "paquetes",
            [tarjeta_paquete(p) for p in paquetes],
        )

    if "destinos" in intenciones:
        destinos = list(
            Destino.objects.filter(activo=True).order_by("-destacado", "nombre").prefetch_related("imagenes")[:6]
        )
        nombres = ", ".join(d.nombre for d in destinos)
        return respuesta(
            f"Algunos destinos que puedes visitar: {nombres}. ¿Cuál te interesa?",
            "destinos",
            [tarjeta_destino(d) for d in destinos[:4]],
        )

    if "reservar" in intenciones:
        return respuesta(
            "Para reservar: 1) elige un paquete y la fecha de salida, "
            "2) registra los datos de los viajeros y, si quieres, "
            "un seguro, 3) confirma y paga en línea con tarjeta, PSE o Nequi. Debes iniciar sesión o registrarte.",
            "reservar",
        )

    if faq and puntaje >= 2:
        return respuesta(faq.respuesta, "faq")

    if "saludo" in intenciones:
        return respuesta(
            "¡Hola! Soy el asistente virtual de SIGOT. Puedo mostrarte destinos, paquetes, precios y ofertas.", "saludo"
        )

    if "despedida" in intenciones:
        return respuesta("¡Con gusto! Que tengas un excelente viaje. 🌎", "despedida", sugerencias=[])

    return respuesta(
        'No entendí tu pregunta. Puedes preguntarme por un destino (por ejemplo, "Cali"), '
        "por precios, ofertas o seguros.",
        "desconocida",
        whatsapp=enlace_whatsapp(settings.SIGOT.get("WHATSAPP_CONTACTO", ""), "Hola, necesito ayuda con SIGOT."),
    )
