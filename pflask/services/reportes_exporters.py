import io

from decimal import Decimal
from xml.sax.saxutils import escape

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, A4, letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
)


TITULOS = {
    "reservas": "Reporte de Reservas por Cancha",
    "ocupacion": "Reporte de Ocupación por Cancha",
    "ingresos": "Reporte de Ingresos por Cancha",
    "estado_canchas": "Reporte de Estado Actual de Canchas",
    "control_pagos": "Reporte de Control de Pagos",
    "actividad_clientes": "Reporte de Actividad de Clientes",
}


CAMPOS_MONETARIOS = {
    "monto",
    "monto_devuelto",
    "total_ingresos",
    "total_pendiente",
    "total_reembolsado",
    "total_pagado",
    "ingreso_neto",
}


ENCABEZADOS = {
    "id_cancha": "ID cancha",
    "nombre_cancha": "Cancha",
    "tipo_deporte": "Deporte",
    "estado_administrativo": "Estado administrativo",
    "activa": "Activa",
    "estado_actual": "Estado actual",
    "hora_consulta": "Fecha y hora de consulta",

    "id_pago": "ID pago",
    "id_reserva": "ID reserva",
    "id_cliente": "ID cliente",
    "cliente": "Cliente",
    "cancha": "Cancha",
    "metodo_pago": "Método de pago",
    "monto": "Monto (Bs)",
    "estado_pago": "Estado del pago",
    "decision": "Decisión",
    "id_usuario_validador": "ID validador",
    "responsable": "Responsable",
    "rol_responsable": "Rol responsable",
    "fecha_pago": "Fecha del pago",
    "fecha_validacion": "Fecha de validación",
    "motivo_rechazo": "Motivo de rechazo",
    "monto_devuelto": "Devuelto (Bs)",

    "nombre_cliente": "Cliente",
    "estado_cliente": "Estado de cuenta",
    "fecha_afiliacion": "Fecha de afiliación",
    "deporte_preferido": "Deporte preferido",
    "actividad": "Actividad",
    "total_reservas": "Total reservas",
    "total_pagado": "Pagado (Bs)",
    "total_reembolsado": "Reembolsado (Bs)",
    "ingreso_neto": "Ingreso neto (Bs)",
    "total_ingresos": "Ingresos netos (Bs)",
    "total_pendiente": "Pendiente (Bs)",
}


PESOS_COLUMNAS = {
    "id_cancha": 0.65,
    "id_pago": 0.65,
    "id_reserva": 0.65,
    "id_cliente": 0.65,
    "id_usuario_validador": 0.8,

    "nombre_cancha": 1.6,
    "nombre_cliente": 1.8,
    "cliente": 1.8,
    "responsable": 1.8,
    "cancha": 1.5,
    "motivo_rechazo": 2.4,

    "fecha_pago": 1.4,
    "fecha_validacion": 1.4,
    "fecha_afiliacion": 1.2,
    "hora_consulta": 1.7,

    "estado_administrativo": 1.4,
    "estado_actual": 1.4,
    "estado_pago": 1.3,
    "decision": 1.3,
    "actividad": 1.3,
}


def _titulo(tipo):
    return TITULOS.get(
        tipo,
        f"Reporte: {tipo}"
    )


def _encabezado(clave):
    return ENCABEZADOS.get(
        clave,
        clave.replace("_", " ").title()
    )


def _formatear_valor(valor):

    if valor is None:
        return "-"

    if isinstance(valor, (float, Decimal)):

        if abs(valor - round(valor)) < 1e-9:
            return str(int(valor))

        return f"{valor:.2f}"

    return str(valor)


def _periodo(tipo, fecha_inicio, fecha_fin):

    if tipo == "estado_canchas":

        return (
            f"Estado operativo consultado el {fecha_inicio}"
            " | Hora de Bolivia"
        )

    if tipo == "control_pagos":

        return (
            f"Fecha del pago: desde {fecha_inicio} "
            f"hasta {fecha_fin}"
        )

    return f"Desde {fecha_inicio} hasta {fecha_fin}"


def _observacion(tipo):

    observaciones = {
        "estado_canchas": (
            "El estado en uso corresponde a una reserva "
            "confirmada dentro del horario consultado."
        ),

        "control_pagos": (
            "Sin registro indica que no existe un validador "
            "identificado. En pagos devueltos se muestra "
            "el responsable de la aprobacion original."
        ),

        "actividad_clientes": (
            "El estado de cuenta es actual. Los movimientos "
            "economicos corresponden a las reservas del "
            "periodo seleccionado."
        ),
    }

    return observaciones.get(tipo, "")


def exportar_excel(
    tipo,
    filas,
    fecha_inicio,
    fecha_fin,
    nombre_empresa="Complejo Deportivo Canchas",
    titulo=None
):

    wb = Workbook()

    ws = wb.active
    ws.title = tipo[:31]

    ws["A1"] = nombre_empresa
    ws["A1"].data_type = "s"
    ws["A1"].font = Font(
        bold=True,
        size=14,
        color="1F2937"
    )

    ws["A2"] = titulo or _titulo(tipo)
    ws["A2"].data_type = "s"
    ws["A2"].font = Font(
        bold=True,
        size=12
    )

    ws["A3"] = _periodo(
        tipo,
        fecha_inicio,
        fecha_fin
    )

    ws["A3"].font = Font(
        italic=True,
        size=10,
        color="6B7280"
    )

    observacion = _observacion(tipo)

    if observacion:

        ws["A4"] = observacion

        ws["A4"].font = Font(
            italic=True,
            size=10,
            color="6B7280"
        )

    fila_actual = 5

    if not filas:

        ws.cell(
            row=fila_actual,
            column=1,
            value="Sin datos en el rango seleccionado."
        )

        ws.column_dimensions["A"].width = 45

    else:

        encabezados = list(filas[0].keys())

        for columna, clave in enumerate(
            encabezados,
            start=1
        ):

            celda = ws.cell(
                row=5,
                column=columna,
                value=_encabezado(clave)
            )

            celda.data_type = "s"

            celda.font = Font(
                bold=True,
                color="FFFFFF"
            )

            celda.fill = PatternFill(
                "solid",
                fgColor="4F46E5"
            )

            celda.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True
            )

        ws.row_dimensions[5].height = 32

        for fila in filas:

            fila_actual += 1

            for columna, clave in enumerate(
                encabezados,
                start=1
            ):

                valor = fila.get(clave)

                if isinstance(valor, Decimal):
                    valor = float(valor)

                celda = ws.cell(
                    row=fila_actual,
                    column=columna,
                    value=valor
                )

                # Evita interpretar textos como formulas.
                if isinstance(valor, str):
                    celda.data_type = "s"

                celda.alignment = Alignment(
                    vertical="center",
                    wrap_text=True
                )

                if (
                    clave in CAMPOS_MONETARIOS
                    and isinstance(valor, (int, float))
                ):

                    celda.number_format = '#,##0.00'

                if fila_actual % 2 == 0:

                    celda.fill = PatternFill(
                        "solid",
                        fgColor="EEF2FF"
                    )

        for columna, clave in enumerate(
            encabezados,
            start=1
        ):

            longitud = len(_encabezado(clave))

            for fila in filas:

                valor = fila.get(clave)

                longitud = max(
                    longitud,
                    len(_formatear_valor(valor))
                )

            ancho = max(
                12,
                min(45, longitud + 3)
            )

            letra = get_column_letter(columna)

            ws.column_dimensions[letra].width = ancho

        ultima_columna = get_column_letter(
            len(encabezados)
        )

        ws.freeze_panes = "A6"

        ws.auto_filter.ref = (
            f"A5:{ultima_columna}{fila_actual}"
        )

        ws.print_title_rows = "5:5"

        ws.page_setup.orientation = "landscape"

        ws.page_setup.paperSize = (
            ws.PAPERSIZE_A3
            if len(encabezados) > 10
            else ws.PAPERSIZE_A4
        )

        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

        ws.sheet_properties.pageSetUpPr.fitToPage = True

    buffer = io.BytesIO()

    wb.save(buffer)

    buffer.seek(0)

    return buffer


def exportar_pdf(
    tipo,
    filas,
    fecha_inicio,
    fecha_fin,
    nombre_empresa="Complejo Deportivo Canchas",
    titulo=None
):

    buffer = io.BytesIO()

    encabezados = (
        list(filas[0].keys())
        if filas
        else []
    )

    if (
        tipo in ("control_pagos", "actividad_clientes")
        or len(encabezados) > 10
    ):

        tamano = landscape(A3)

    elif tipo == "estado_canchas":

        tamano = landscape(A4)

    else:

        tamano = landscape(letter)

    doc = SimpleDocTemplate(
        buffer,
        pagesize=tamano,
        leftMargin=30,
        rightMargin=30,
        topMargin=30,
        bottomMargin=35
    )

    estilos = getSampleStyleSheet()

    estilo_titulo = ParagraphStyle(
        "TituloR",
        parent=estilos["Title"],
        textColor=colors.HexColor("#111827"),
        fontSize=16,
        leading=20
    )

    estilo_sub = ParagraphStyle(
        "SubR",
        parent=estilos["Normal"],
        textColor=colors.HexColor("#6B7280"),
        fontSize=10,
        leading=13
    )

    estilo_encabezado = ParagraphStyle(
        "EncabezadoR",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.white,
        alignment=1,
        splitLongWords=True
    )

    estilo_celda = ParagraphStyle(
        "CeldaR",
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        alignment=0,
        splitLongWords=True
    )

    elementos = [

        Paragraph(
            escape(str(nombre_empresa)),
            estilo_titulo
        ),

        Paragraph(
            escape(str(titulo or _titulo(tipo))),
            estilos["Heading2"]
        ),

        Paragraph(
            escape(_periodo(
                tipo,
                fecha_inicio,
                fecha_fin
            )),
            estilo_sub
        ),

        Spacer(1, 8),

    ]

    observacion = _observacion(tipo)

    if observacion:

        elementos.append(
            Paragraph(
                escape(observacion),
                estilo_sub
            )
        )

        elementos.append(
            Spacer(1, 8)
        )

    if not filas:

        elementos.append(
            Paragraph(
                "Sin datos en el rango seleccionado.",
                estilos["Normal"]
            )
        )

    else:

        data = [[

            Paragraph(
                escape(_encabezado(clave)),
                estilo_encabezado
            )

            for clave in encabezados

        ]]

        for fila in filas:

            valores = []

            for clave in encabezados:

                valor = fila.get(clave)

                if (
                    clave in CAMPOS_MONETARIOS
                    and isinstance(
                        valor,
                        (int, float, Decimal)
                    )
                ):

                    contenido = f"{valor:,.2f}"

                else:

                    contenido = _formatear_valor(valor)

                valores.append(
                    Paragraph(
                        escape(contenido).replace(
                            "\n", "<br/>"
                        ),
                        estilo_celda
                    )
                )

            data.append(valores)

        pesos = [

            PESOS_COLUMNAS.get(clave, 1.0)

            for clave in encabezados

        ]

        ancho_disponible = doc.width - 12

        suma_pesos = sum(pesos)

        anchos = [

            ancho_disponible * peso / suma_pesos

            for peso in pesos

        ]

        tabla = Table(
            data,
            colWidths=anchos,
            repeatRows=1,
            hAlign="CENTER",
            splitByRow=1,
            splitInRow=1
        )

        tabla.setStyle(TableStyle([

            (
                "BACKGROUND",
                (0, 0), (-1, 0),
                colors.HexColor("#4F46E5")
            ),

            (
                "GRID",
                (0, 0), (-1, -1),
                0.4,
                colors.HexColor("#CBD5E1")
            ),

            (
                "VALIGN",
                (0, 0), (-1, -1),
                "MIDDLE"
            ),

            (
                "TOPPADDING",
                (0, 0), (-1, -1),
                5
            ),

            (
                "BOTTOMPADDING",
                (0, 0), (-1, -1),
                5
            ),

            (
                "LEFTPADDING",
                (0, 0), (-1, -1),
                3
            ),

            (
                "RIGHTPADDING",
                (0, 0), (-1, -1),
                3
            ),

            (
                "ROWBACKGROUNDS",
                (0, 1), (-1, -1),
                [
                    colors.white,
                    colors.HexColor("#EEF2FF")
                ]
            ),

        ]))

        elementos.append(tabla)

        elementos.append(Spacer(1, 10))

        elementos.append(
            Paragraph(
                f"Total de registros: {len(filas)}",
                estilo_sub
            )
        )

    def pie_pagina(canvas, documento):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(
            colors.HexColor("#6B7280")
        )

        canvas.drawRightString(
            documento.pagesize[0] - 30,
            18,
            f"Pagina {documento.page}"
        )

        canvas.restoreState()

    doc.build(
        elementos,
        onFirstPage=pie_pagina,
        onLaterPages=pie_pagina
    )

    buffer.seek(0)

    return buffer
