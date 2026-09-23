import io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer


def _titulo(tipo):
    return {
        "reservas": "Reporte de Reservas por Cancha",
        "ocupacion": "Reporte de Ocupación por Cancha",
        "ingresos": "Reporte de Ingresos por Cancha",
    }.get(tipo, f"Reporte: {tipo}")


def exportar_excel(tipo, filas, fecha_inicio, fecha_fin):
    wb = Workbook()
    ws = wb.active
    ws.title = tipo[:31]

    ws["A1"] = _titulo(tipo)
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Desde {fecha_inicio} hasta {fecha_fin}"
    ws["A2"].font = Font(italic=True, size=10)

    fila_actual = 4
    if not filas:
        ws.cell(row=fila_actual, column=1, value="Sin datos en el rango seleccionado.")
    else:
        encabezados = list(filas[0].keys())
        for col, enc in enumerate(encabezados, start=1):
            c = ws.cell(row=fila_actual, column=col, value=enc)
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="4472C4")
            c.alignment = Alignment(horizontal="center")

        for fila in filas:
            fila_actual += 1
            for col, valor in enumerate(fila.values(), start=1):
                ws.cell(row=fila_actual, column=col, value=valor)

        for col in range(1, len(encabezados) + 1):
            ws.column_dimensions[ws.cell(row=4, column=col).column_letter].width = 18

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def exportar_pdf(tipo, filas, fecha_inicio, fecha_fin):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(letter),
        leftMargin=30, rightMargin=30, topMargin=30, bottomMargin=30,
    )
    estilos = getSampleStyleSheet()
    elementos = [
        Paragraph(_titulo(tipo), estilos["Title"]),
        Paragraph(f"Desde {fecha_inicio} hasta {fecha_fin}", estilos["Normal"]),
        Spacer(1, 12),
    ]

    if not filas:
        elementos.append(Paragraph("Sin datos en el rango seleccionado.", estilos["Normal"]))
    else:
        encabezados = list(filas[0].keys())
        data = [encabezados] + [[str(v) for v in f.values()] for f in filas]
        tabla = Table(data, repeatRows=1)
        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4472C4")),
            ("TEXTCOLOR",  (0, 0), (-1, 0), colors.whitesmoke),
            ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID",       (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE",   (0, 0), (-1, -1), 8),
            ("ALIGN",      (0, 0), (-1, 0), "CENTER"),
            ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F2F2")]),
        ]))
        elementos.append(tabla)

    doc.build(elementos)
    buffer.seek(0)
    return buffer