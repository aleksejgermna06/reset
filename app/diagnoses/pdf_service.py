import os
from datetime import datetime
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

try:
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            pdfmetrics.registerFont(TTFont("MainFont", path))
            FONT_NAME = "MainFont"
            break
    else:
        FONT_NAME = "Helvetica"
except:
    FONT_NAME = "Helvetica"


class DiagnosisPDFService:
    @staticmethod
    def generate_diagnosis_report(diagnosis_data: dict) -> BytesIO:
        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
        )

        styles = getSampleStyleSheet()

        for name in [
            "MainTitle",
            "DocTitle",
            "SectionHead",
            "BodyText",
            "InfoText",
            "FooterText",
        ]:
            if name in styles.byName:
                del styles.byName[name]

        styles.add(
            ParagraphStyle(
                name="MainTitle",
                fontName=FONT_NAME,
                fontSize=24,
                textColor=colors.HexColor("#2e7d32"),
                alignment=TA_CENTER,
                spaceAfter=8,
                leading=30,
            )
        )

        styles.add(
            ParagraphStyle(
                name="DocTitle",
                fontName=FONT_NAME,
                fontSize=12,
                textColor=colors.HexColor("#666666"),
                alignment=TA_CENTER,
                spaceAfter=20,
            )
        )

        styles.add(
            ParagraphStyle(
                name="SectionHead",
                fontName=FONT_NAME,
                fontSize=14,
                textColor=colors.HexColor("#2e7d32"),
                alignment=TA_LEFT,
                spaceBefore=15,
                spaceAfter=8,
                leading=18,
            )
        )

        styles.add(
            ParagraphStyle(
                name="BodyText",
                fontName=FONT_NAME,
                fontSize=10,
                textColor=colors.HexColor("#333333"),
                alignment=TA_JUSTIFY,
                leading=15,
                spaceAfter=8,
            )
        )

        styles.add(
            ParagraphStyle(
                name="InfoText",
                fontName=FONT_NAME,
                fontSize=10,
                textColor=colors.HexColor("#555555"),
                alignment=TA_LEFT,
                leading=14,
            )
        )

        styles.add(
            ParagraphStyle(
                name="FooterText",
                fontName=FONT_NAME,
                fontSize=8,
                textColor=colors.HexColor("#999999"),
                alignment=TA_CENTER,
                leading=10,
            )
        )

        story = []

        story.append(Paragraph("Detective for Plants", styles["MainTitle"]))
        story.append(Paragraph("Официальное заключение эксперта", styles["DocTitle"]))
        story.append(Spacer(1, 15))

        info_data = [
            ["Номер заявки:", f"#{diagnosis_data.get('request_id', '—')}"],
            [
                "Дата выдачи:",
                diagnosis_data.get("created_at", datetime.now().strftime("%d.%m.%Y")),
            ],
            ["Пациент:", diagnosis_data.get("client_name", "Не указан")],
        ]

        info_table = Table(info_data, colWidths=[45 * mm, 90 * mm])
        info_table.setStyle(
            TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#2e7d32")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f5f5f5")),
                ]
            )
        )
        story.append(info_table)
        story.append(Spacer(1, 20))

        story.append(Paragraph("Клинический диагноз", styles["SectionHead"]))

        diagnosis_text = diagnosis_data.get("diagnosis_text", "—")
        diagnosis_para = Paragraph(diagnosis_text, styles["BodyText"])

        diagnosis_box = Table([[diagnosis_para]], colWidths=[140 * mm])
        diagnosis_box.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#e8f5e9")),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#a5d6a7")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 10),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                    ("TOPPADDING", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ]
            )
        )
        story.append(diagnosis_box)
        story.append(Spacer(1, 10))

        if diagnosis_data.get("treatment_plan"):
            story.append(Paragraph("План лечения", styles["SectionHead"]))
            story.append(
                Paragraph(diagnosis_data["treatment_plan"], styles["BodyText"])
            )
            story.append(Spacer(1, 10))

        if diagnosis_data.get("treatment_text"):
            story.append(Paragraph("⚕Рекомендации по лечению", styles["SectionHead"]))
            story.append(
                Paragraph(diagnosis_data["treatment_text"], styles["BodyText"])
            )
            story.append(Spacer(1, 10))

        if diagnosis_data.get("prevention"):
            story.append(Paragraph("Профилактика", styles["SectionHead"]))
            story.append(Paragraph(diagnosis_data["prevention"], styles["BodyText"]))
            story.append(Spacer(1, 10))

        if diagnosis_data.get("recommendation"):
            story.append(
                Paragraph("Дополнительные рекомендации", styles["SectionHead"])
            )
            story.append(
                Paragraph(diagnosis_data["recommendation"], styles["BodyText"])
            )
            story.append(Spacer(1, 15))

        story.append(Spacer(1, 10))

        expert_data = [
            ["Эксперт:", diagnosis_data.get("expert_name", "Эксперт")],
            ["Сервис:", "Detective for Plants"],
            ["Контакты:", "support@detectiveplants.ru"],
        ]

        expert_table = Table(expert_data, colWidths=[35 * mm, 100 * mm])
        expert_table.setStyle(
            TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#2e7d32")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fafafa")),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#e0e0e0")),
                ]
            )
        )
        story.append(expert_table)

        story.append(Spacer(1, 20))
        story.append(Paragraph("_________________________", styles["InfoText"]))
        story.append(Paragraph("Подпись эксперта", styles["FooterText"]))

        story.append(Spacer(1, 15))
        story.append(Paragraph("─" * 70, styles["FooterText"]))
        story.append(Spacer(1, 5))

        story.append(
            Paragraph(
                "Данное заключение носит рекомендательный характер. "
                "При ухудшении состояния растения рекомендуется повторная консультация.",
                styles["FooterText"],
            )
        )
        story.append(Spacer(1, 5))
        story.append(
            Paragraph(
                "© 2026 Detective for Plants — профессиональная диагностика растений",
                styles["FooterText"],
            )
        )

        doc.build(story)
        buffer.seek(0)
        return buffer
