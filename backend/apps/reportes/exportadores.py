"""Exportación de reportes a Excel (openpyxl) y PDF (ReportLab)."""

from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from apps.comun.pdf import generar_pdf
from apps.comun.utils import formato_cop

FORMATO_NUMERO = {"moneda": '"$"#,##0', "numero": "#,##0", "porcentaje": '0.0"%"', "fecha": "DD/MM/YYYY"}


def texto(valor, tipo):
    if valor is None:
        return "-"
    if tipo == "moneda":
        return formato_cop(valor)
    if tipo == "fecha":
        return valor.strftime("%d/%m/%Y")
    if tipo == "porcentaje":
        return f"{valor}%"
    return str(valor)


def descripcion_filtros(filtros):
    partes = [f"{clave.replace('_', ' ')}: {valor}" for clave, valor in filtros.items() if valor and clave != "formato"]
    return " · ".join(partes) or "Sin filtros"


def a_excel(reporte, filtros) -> bytes:
    libro = Workbook()
    hoja = libro.active
    hoja.title = reporte["titulo"][:31]
    columnas = reporte["columnas"]
    hoja.append([reporte["titulo"]])
    hoja["A1"].font = Font(bold=True, size=14, color="0E7490")
    hoja.append([f"Filtros: {descripcion_filtros(filtros)}"])
    hoja.append([])
    hoja.append([c["titulo"] for c in columnas])
    for celda in hoja[4]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor="0E7490")
        celda.alignment = Alignment(horizontal="center")
    for fila in reporte["filas"]:
        hoja.append(
            [
                float(fila[c["clave"]])
                if c["tipo"] in ("moneda", "porcentaje") and fila[c["clave"]] is not None
                else fila[c["clave"]]
                for c in columnas
            ]
        )
    for indice, columna in enumerate(columnas, start=1):
        letra = get_column_letter(indice)
        formato = FORMATO_NUMERO.get(columna["tipo"])
        if formato:
            for celda in hoja[letra][4:]:
                celda.number_format = formato
        largo = max(
            [len(columna["titulo"])] + [len(texto(f[columna["clave"]], columna["tipo"])) for f in reporte["filas"]]
        )
        hoja.column_dimensions[letra].width = min(max(largo + 2, 10), 45)
    hoja.freeze_panes = "A5"
    salida = BytesIO()
    libro.save(salida)
    return salida.getvalue()


def a_pdf(reporte, filtros) -> bytes:
    columnas = reporte["columnas"]
    filas = [[c["titulo"] for c in columnas]] + [
        [texto(f[c["clave"]], c["tipo"]) for c in columnas] for f in reporte["filas"]
    ]
    resumen = [
        (clave.replace("_", " ").capitalize(), formato_cop(valor) if "valor" in clave or "ingresos" in clave else valor)
        for clave, valor in reporte.get("resumen", {}).items()
        if valor is not None and not isinstance(valor, dict)
    ]
    return generar_pdf(
        reporte["titulo"],
        subtitulo=f"Filtros: {descripcion_filtros(filtros)}",
        secciones=[
            {"titulo": "Resumen", "tipo": "datos", "filas": resumen},
            {"titulo": "Detalle", "tipo": "tabla", "filas": filas},
        ],
        horizontal=len(columnas) > 5,
    )
