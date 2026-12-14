"""Generación de documentos PDF (cotizaciones, comprobantes y reportes) con ReportLab."""

from io import BytesIO
from xml.sax.saxutils import escape

from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

COLOR_PRIMARIO = colors.HexColor("#0e7490")
COLOR_TEXTO_SUAVE = colors.HexColor("#475569")


def _estilos():
    estilos = getSampleStyleSheet()
    estilos.add(ParagraphStyle("Marca", parent=estilos["Title"], textColor=COLOR_PRIMARIO, fontSize=18, spaceAfter=2))
    estilos.add(
        ParagraphStyle("Subtitulo", parent=estilos["Normal"], textColor=COLOR_TEXTO_SUAVE, fontSize=9, spaceAfter=10)
    )
    estilos.add(
        ParagraphStyle("Seccion", parent=estilos["Heading3"], textColor=COLOR_PRIMARIO, spaceBefore=10, spaceAfter=4)
    )
    estilos.add(ParagraphStyle("Celda", parent=estilos["Normal"], fontSize=8, leading=10))
    estilos.add(
        ParagraphStyle(
            "CeldaTitulo",
            parent=estilos["Normal"],
            fontSize=8,
            leading=10,
            textColor=colors.white,
            fontName="Helvetica-Bold",
        )
    )
    return estilos


def _celda(valor, estilo):
    return Paragraph(escape("" if valor is None else str(valor)), estilo)


def _tabla(filas, estilos, anchos=None, encabezado=True):
    datos = []
    for indice, fila in enumerate(filas):
        estilo = estilos["CeldaTitulo"] if encabezado and indice == 0 else estilos["Celda"]
        datos.append([_celda(valor, estilo) for valor in fila])
    tabla = Table(datos, colWidths=anchos, repeatRows=1 if encabezado else 0)
    comandos = [
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1 if encabezado else 0), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]
    if encabezado:
        comandos.append(("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARIO))
    tabla.setStyle(TableStyle(comandos))
    return tabla


def generar_pdf(titulo, subtitulo="", secciones=(), horizontal=False) -> bytes:
    """
    secciones: lista de diccionarios
        {"titulo": "Datos", "tipo": "datos", "filas": [("Etiqueta", "valor"), ...]}
        {"titulo": "Detalle", "tipo": "tabla", "filas": [[encabezados...], [valores...], ...]}
    """
    buffer = BytesIO()
    tamano = landscape(A4) if horizontal else A4
    documento = SimpleDocTemplate(
        buffer,
        pagesize=tamano,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title=titulo,
        author="SIGOT",
    )
    estilos = _estilos()
    generado = timezone.localtime().strftime("%d/%m/%Y %H:%M")
    elementos = [
        Paragraph("SIGOT · Sistema Integral de Gestión para Operadores Turísticos", estilos["Subtitulo"]),
        Paragraph(escape(titulo), estilos["Marca"]),
        Paragraph(escape(subtitulo or f"Generado el {generado}"), estilos["Subtitulo"]),
    ]
    ancho_util = tamano[0] - 3 * cm
    for seccion in secciones:
        if seccion.get("titulo"):
            elementos.append(Paragraph(escape(seccion["titulo"]), estilos["Seccion"]))
        filas = seccion.get("filas") or []
        if not filas:
            elementos.append(Paragraph("Sin información para los filtros seleccionados.", estilos["Celda"]))
            continue
        if seccion.get("tipo") == "datos":
            elementos.append(_tabla(filas, estilos, anchos=[ancho_util * 0.35, ancho_util * 0.65], encabezado=False))
        else:
            elementos.append(_tabla(filas, estilos, anchos=seccion.get("anchos")))
        elementos.append(Spacer(1, 6))

    def pie_de_pagina(lienzo, doc):
        lienzo.saveState()
        lienzo.setFont("Helvetica", 7)
        lienzo.setFillColor(COLOR_TEXTO_SUAVE)
        lienzo.drawString(1.5 * cm, 0.8 * cm, f"SIGOT · Generado el {generado}")
        lienzo.drawRightString(tamano[0] - 1.5 * cm, 0.8 * cm, f"Página {doc.page}")
        lienzo.restoreState()

    documento.build(elementos, onFirstPage=pie_de_pagina, onLaterPages=pie_de_pagina)
    return buffer.getvalue()
