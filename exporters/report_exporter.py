from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)


# ==================================================
# 1. STRUCTURATION DU COMPTE RENDU
# ==================================================

def report_sections(report):

    meeting = report["reunion"]

    sections = [
        (
            "Informations générales",
            [
                f"Titre : {meeting['titre']}",
                f"Date : {meeting['date'] or 'Non renseignée'}",
                "Participants : " + (
                    ", ".join(meeting["participants"])
                    or "Non renseignés"
                )
            ]
        ),
        (
            "Résumé",
            [report["resume"]]
        )
    ]

    decisions = []

    for i, item in enumerate(report["decisions"], 1):

        decisions.append(
            f"{i}. {item['decision']}"
        )

        for source in item.get("sources", []):

            decisions.append(
                f"Source {source['id']} - "
                f"{source['intervenant'] or 'Intervenant inconnu'} : "
                f"{source['texte']}"
            )

    sections.append((
        "Décisions",
        decisions or ["Aucune décision identifiée."]
    ))

    actions = []

    for i, item in enumerate(report["actions"], 1):

        actions.append(
            f"{i}. {item['action']}"
        )

        actions.append(
            f"Responsable : "
            f"{item['responsable'] or 'Non renseigné'}"
        )

        actions.append(
            f"Échéance : "
            f"{item['echeance'] or 'Non renseignée'}"
        )

        for source in item.get("sources", []):

            actions.append(
                f"Source {source['id']} - "
                f"{source['intervenant'] or 'Intervenant inconnu'} : "
                f"{source['texte']}"
            )

    sections.append((
        "Actions à réaliser",
        actions or ["Aucune action identifiée."]
    ))

    return sections


# ==================================================
# 2. EXPORTATION TXT
# ==================================================

def export_txt(report):

    lines = [
        "MEETINSIGHT AI",
        "COMPTE RENDU DE RÉUNION",
        "=" * 50,
        "Document généré par IA, à vérifier avant diffusion."
    ]

    for title, content in report_sections(report):

        lines.append("")
        lines.append(title.upper())
        lines.append("-" * 40)

        lines.extend(content)

    lines.extend([
        "",
        "Les sources correspondent à la génération originale."
    ])

    return "\n".join(lines).encode("utf-8")


# ==================================================
# 3. EXPORTATION PDF
# ==================================================

def export_pdf(report):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45,
        title=report["reunion"]["titre"],
        author="MeetInsight AI"
    )

    styles = getSampleStyleSheet()

    styles["Title"].textColor = colors.HexColor("#14243C")
    styles["Title"].fontSize = 24

    styles["Heading2"].textColor = colors.HexColor("#2563EB")
    styles["Heading2"].spaceBefore = 16
    styles["Heading2"].spaceAfter = 10

    styles["BodyText"].fontSize = 10
    styles["BodyText"].leading = 15

    styles.add(
        ParagraphStyle(
            name="SourceText",
            parent=styles["BodyText"],
            fontSize=9,
            leading=12,
            leftIndent=12,
            textColor=colors.HexColor("#64748B")
        )
    )

    elements = [
        Paragraph(
            "MeetInsight AI",
            styles["Title"]
        ),
        Paragraph(
            "Compte rendu de réunion",
            styles["Heading1"]
        ),
        Paragraph(
            "Document généré par IA, à vérifier avant diffusion.",
            styles["SourceText"]
        ),
        Spacer(1, 15)
    ]

    for title, content in report_sections(report):

        elements.append(
            Paragraph(
                escape(title),
                styles["Heading2"]
            )
        )

        for line in content:

            safe_text = escape(str(line)).replace(
                "\n", "<br/>"
            )

            style = (
                styles["SourceText"]
                if line.startswith("Source ")
                else styles["BodyText"]
            )

            elements.append(
                Paragraph(
                    safe_text,
                    style
                )
            )

            elements.append(Spacer(1, 5))

        elements.append(Spacer(1, 10))

    elements.append(
        Paragraph(
            "Les sources correspondent à la génération originale.",
            styles["SourceText"]
        )
    )

    document.build(elements)

    return buffer.getvalue()
