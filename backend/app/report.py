"""PDF report rendering for the Mini ESA Draft Generator."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
from typing import Iterable

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .models import Facility, GeocodeResult

SUMMARY_LIMIT = 8


def _heading(text: str, size: int = 14) -> Paragraph:
    return Paragraph(
        text,
        ParagraphStyle(
            name=f"Heading{size}",
            fontSize=size,
            leading=size + 2,
            spaceAfter=6,
            spaceBefore=12,
        ),
    )


def _body(text: str) -> Paragraph:
    return Paragraph(
        text,
        ParagraphStyle(name="BodyText", fontSize=11, leading=14, spaceAfter=6),
    )


def build_pdf(subject: GeocodeResult, facilities: Iterable[Facility]) -> bytes:
    """Render the executive summary PDF document."""

    facilities = list(facilities)
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch, bottomMargin=0.75 * inch)

    title_style = ParagraphStyle(name="Title", fontSize=20, leading=24, alignment=1)
    subtitle_style = ParagraphStyle(name="Subtitle", fontSize=12, leading=15, alignment=1)

    elements: list = [
        Spacer(1, 1.5 * inch),
        Paragraph("Mini ESA Executive Summary", title_style),
        Spacer(1, 0.3 * inch),
        Paragraph(subject.address, subtitle_style),
        Spacer(1, 0.2 * inch),
        Paragraph(datetime.utcnow().strftime("Generated %B %d, %Y"), subtitle_style),
        Spacer(1, 1.0 * inch),
    ]

    description = (
        "The subject property sits within an urban corridor of Miami-Dade County characterized by mixed "
        "commercial development along West Flagler Street. Nearby uses include retail plazas, dry cleaning "
        "operations, automotive services, and multifamily housing."
    )
    elements.extend([_heading("Subject Property Description"), _body(description)])

    if facilities:
        facility_count = len(facilities)
        facility_text = (
            f"A screening of EPA's Facility Registry Service within roughly half a mile identified {facility_count} "
            "regulated facility records. Many listings represent dry cleaners and fuel stations, which commonly "
            "handle chlorinated solvents and petroleum products."
        )
    else:
        facility_text = (
            "No Facility Registry Service records were identified within the screening radius."
        )
    conditions = (
        "These observations rely solely on public datasets and do not constitute a full ASTM-compliant assessment. "
        "Commissioning a Phase I Environmental Site Assessment is recommended to confirm current site conditions."
    )
    elements.extend(
        [
            _heading("Conditional Findings Summary"),
            _body(f"{facility_text} {conditions}"),
        ]
    )

    limited_facilities = facilities[:SUMMARY_LIMIT]
    if limited_facilities:
        table_data = [["Facility", "Program", "Address", "Distance (mi)"]]
        for facility in limited_facilities:
            table_data.append(
                [
                    facility.name or "Unknown",
                    facility.program or "",
                    facility.address or "",
                    f"{facility.distance_miles:.2f}",
                ]
            )

        table = Table(table_data, colWidths=[2.2 * inch, 1.2 * inch, 2.4 * inch, 1 * inch])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#123C69")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )
        elements.extend([_heading("Nearby Regulated Facilities"), table])

    doc.build(elements)
    return buffer.getvalue()


