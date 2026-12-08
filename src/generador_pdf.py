from datetime import datetime
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

AVISO_LEGAL = (
    "AVISO LEGAL: Este informe fue generado automaticamente por DatosClaros con fines "
    "informativos y educativos basados en la Ley N. 29733 y el D.S. N. 016-2024-JUS. "
    "No constituye asesoria juridica vinculante ni reemplaza la consulta con un abogado."
)


def _dibujar_pie_pagina(canvas, doc):
    """Dibuja el aviso legal en el pie de cada pagina del PDF (RQ-CAL-015)."""
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.grey)
    canvas.drawString(40, 28, AVISO_LEGAL[:112])
    canvas.drawString(40, 18, AVISO_LEGAL[112:] + f"   |   Pagina {doc.page}")
    canvas.restoreState()


def generar_pdf_diagnostico(nombre_bodega: str, resultado: dict) -> BytesIO:
    """Genera el informe PDF en memoria RAM (sin guardar archivos en servidor)."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=50,
    )

    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle(
        "TituloDatosClaros",
        parent=estilos["Heading1"],
        fontSize=16,
        textColor=colors.HexColor("#0F4C81"),
        spaceAfter=6,
    )
    estilo_subtitulo = ParagraphStyle(
        "Subtitulo",
        parent=estilos["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#1F2937"),
        spaceBefore=10,
        spaceAfter=4,
    )
    estilo_normal = ParagraphStyle(
        "TextoNormal",
        parent=estilos["Normal"],
        fontSize=9.5,
        leading=13,
    )
    estilo_legal = ParagraphStyle(
        "CitaLegal",
        parent=estilos["Normal"],
        fontSize=8.5,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=8,
    )

    elementos = []
    comercio = nombre_bodega.strip() if nombre_bodega.strip() else "Bodega / Comercio Minorista"
    fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")

    elementos.append(Paragraph("DatosClaros — Plan de Cumplimiento Ley N. 29733", estilo_titulo))
    elementos.append(Paragraph(f"<b>Comercio evaluado:</b> {comercio} &nbsp;|&nbsp; <b>Fecha:</b> {fecha_actual}", estilo_normal))
    elementos.append(Spacer(1, 8))
    elementos.append(Paragraph(f"<i>{AVISO_LEGAL}</i>", estilo_legal))
    elementos.append(Spacer(1, 6))

    elementos.append(
        Paragraph(
            f"<b>Resumen:</b> Se identificaron <b>{resultado['total']}</b> acciones recomendadas "
            f"({len(resultado['altas'])} de prioridad Alta y {len(resultado['medias'])} de prioridad Media).",
            estilo_normal,
        )
    )
    elementos.append(Spacer(1, 10))

    if resultado["total"] == 0:
        elementos.append(
            Paragraph(
                "Excelente! Segun tus respuestas actuales, tu bodega cumple con las practicas basicas "
                "evaluadas o no realiza tratamientos de datos personales de riesgo.",
                estilo_normal,
            )
        )
    else:
        for idx, regla in enumerate(resultado["altas"] + resultado["medias"], start=1):
            elementos.append(
                Paragraph(
                    f"{idx}. [{regla['prioridad'].upper()}] {regla['titulo']} ({regla['id_regla']})",
                    estilo_subtitulo,
                )
            )
            elementos.append(Paragraph(f"<b>Que hacer hoy:</b> {regla['accion_practica']}", estilo_normal))
            elementos.append(
                Paragraph(
                    f"<b>Base legal:</b> {regla['articulo_ley']} ({regla['norma']} — "
                    f"v{regla['version']}, rev. {regla['fecha_revision']})",
                    estilo_legal,
                )
            )

    doc.build(elementos, onFirstPage=_dibujar_pie_pagina, onLaterPages=_dibujar_pie_pagina)
    buffer.seek(0)
    return buffer