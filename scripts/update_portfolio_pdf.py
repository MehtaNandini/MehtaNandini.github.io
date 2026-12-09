#!/usr/bin/env python3
"""Reorder the portfolio PDF to match the projects shown on the website."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_PDF = ROOT / "public" / "Nandini_Mehta_Portfolio.pdf"
OUTPUT_PDF = ROOT / "output" / "pdf" / "NandiniMehta_Portfolio_All_Projects.pdf"

# Keep this list in the same order and wording as app/projectData.ts.
PROJECT_TITLES = [
    "Enterprise AI Delivery Workbench",
    "EnergyML Research Platform",
    "Document Classification & Extraction (NLP/OCR)",
    "RAG-Based LLM Application",
    "Manufacturing Knowledge Graph & Semantic Search Platform",
    "Agentic AI Assistant with LangGraph",
    "ClaimVision AI — Multimodal Insurance Claim Analyzer",
    "Real-Time Vehicle Fault & Emission Anomaly Detection Platform",
    "Applied Computer Vision & Machine Learning Portfolio",
    "Euro 7 Automotive Data & ML Pipeline",
    "CaseLedger AI — Regulated Case-File Intelligence",
]

# The current PDF includes three legacy projects before the website projects.
# These zero-based page indices select the project pages in roadmap order.
ROADMAP_ORDER_IN_15_PAGE_PDF = [8, 9, 6, 10, 11, 12, 5, 3, 13, 4, 7]

PANEL = HexColor("#EEF3F7")
NAVY = HexColor("#20384C")
BLUE = HexColor("#2059A1")
WHITE = HexColor("#FFFFFF")
MUTED = HexColor("#596779")

PROJECT_GALLERIES = {
    7: [
        ("claimvision-ai/01-dashboard.png", "Claims dashboard"),
        ("claimvision-ai/03-ai-insights.png", "AI-assisted insights"),
        ("claimvision-ai/04-primary-damage.png", "Primary damage analysis"),
    ],
    8: [
        ("vehicle-anomaly/02-dashboard-anomaly.png", "Fleet anomaly dashboard"),
        ("vehicle-anomaly/03-anomaly-logs.png", "Anomaly logs"),
        ("vehicle-anomaly/06-telemetry-vh103.png", "Live vehicle telemetry"),
    ],
}


def draw_project_gallery(pdf: canvas.Canvas, page_width: float, project_number: int) -> None:
    """Replace the single screenshot with three project-specific screenshots."""
    gallery = PROJECT_GALLERIES.get(project_number)
    if not gallery:
        return

    # Cover the original screenshot while keeping its section heading and footer.
    pdf.setFillColor(WHITE)
    pdf.rect(64, 96, page_width - 128, 285, fill=1, stroke=0)

    card_width = 230
    card_height = 130
    image_width = card_width - 10
    image_height = 104
    positions = [(70, 241), (312, 241), (191, 101)]

    for (relative_path, caption), (x, y) in zip(gallery, positions):
        pdf.setFillColor(WHITE)
        pdf.setStrokeColor(HexColor("#D6E0E8"))
        pdf.setLineWidth(0.7)
        pdf.roundRect(x, y, card_width, card_height, 4, fill=1, stroke=1)

        image_path = ROOT / "public" / "projects" / relative_path
        if not image_path.is_file():
            raise FileNotFoundError(f"Missing project screenshot: {image_path}")
        pdf.setFillColor(HexColor("#F3F6F8"))
        pdf.rect(x + 5, y + 18, image_width, image_height + 2, fill=1, stroke=0)
        pdf.drawImage(
            str(image_path),
            x + 5,
            y + 20,
            width=image_width,
            height=image_height,
            preserveAspectRatio=True,
            anchor="c",
            mask="auto",
        )

        pdf.setFillColor(NAVY)
        pdf.setFont("Times-Bold", 8.5)
        pdf.drawString(x + 7, y + 6, caption)


def make_cover() -> BytesIO:
    """Restore the portfolio introduction shown on the original cover page."""
    stream = BytesIO()
    page_width, page_height = letter
    pdf = canvas.Canvas(stream, pagesize=letter, pageCompression=1)

    left = 38
    right = page_width - 38
    available_width = right - left

    pdf.setFillColor(NAVY)
    pdf.setFont("Times-Bold", 36)
    pdf.drawString(left, page_height - 82, "NANDINI MEHTA")

    pdf.setFillColor(HexColor("#111111"))
    pdf.setFont("Times-Bold", 15)
    pdf.drawString(left, page_height - 107, "SOFTWARE ENGINEERING PORTFOLIO")

    contacts = [
        ("mehtanandini.github.io", "https://mehtanandini.github.io/"),
        ("GitHub", "https://github.com/mehtanandini"),
        ("LinkedIn", "https://www.linkedin.com/in/mehtanandini"),
        ("nandimehta2204@gmail.com", "mailto:nandimehta2204@gmail.com"),
        ("+49 1763 4668 019", "tel:+4917634668019"),
    ]
    contact_font_size = 10.5
    separator = "   |   "
    line_width = sum(stringWidth(label, "Times-Roman", contact_font_size) for label, _ in contacts)
    line_width += stringWidth(separator, "Times-Roman", contact_font_size) * (len(contacts) - 1)
    if line_width > available_width:
        contact_font_size *= available_width / line_width

    x = left
    contact_y = page_height - 130
    for index, (label, destination) in enumerate(contacts):
        pdf.setFillColor(BLUE)
        pdf.setFont("Times-Roman", contact_font_size)
        width = stringWidth(label, "Times-Roman", contact_font_size)
        pdf.drawString(x, contact_y, label)
        pdf.setStrokeColor(BLUE)
        pdf.setLineWidth(0.45)
        pdf.line(x, contact_y - 1.5, x + width, contact_y - 1.5)
        pdf.linkURL(destination, (x, contact_y - 2, x + width, contact_y + contact_font_size), relative=0)
        x += width
        if index < len(contacts) - 1:
            pdf.setFillColor(HexColor("#111111"))
            pdf.setFont("Times-Roman", contact_font_size)
            pdf.drawString(x, contact_y, separator)
            x += stringWidth(separator, "Times-Roman", contact_font_size)

    rule_y = page_height - 154
    pdf.setStrokeColor(BLUE)
    pdf.setLineWidth(1.35)
    pdf.line(left, rule_y, right, rule_y)

    headline = "Software systems built for reliability, traceability and measurable outcomes."
    headline_size = 21
    while stringWidth(headline, "Times-Bold", headline_size) > available_width:
        headline_size -= 0.25
    pdf.setFillColor(NAVY)
    pdf.setFont("Times-Bold", headline_size)
    headline_y = rule_y - 25
    pdf.drawString(left, headline_y, headline)

    introduction = (
        "This portfolio highlights selected work across backend services, full stack applications, "
        "data engineering, applied AI, automated testing, CI/CD, monitoring, high volume data "
        "workflows and production focused software development."
    )
    body_font_size = 11
    leading = 18
    pdf.setFillColor(MUTED)
    pdf.setFont("Times-Roman", body_font_size)
    body_y = headline_y - 24
    for line in simpleSplit(introduction, "Times-Roman", body_font_size, available_width):
        pdf.drawString(left, body_y, line)
        body_y -= leading

    index_heading_y = body_y - 30
    pdf.setFillColor(BLUE)
    pdf.setFont("Times-Bold", 10)
    pdf.drawString(left, index_heading_y, "PROJECT INDEX")
    pdf.setStrokeColor(BLUE)
    pdf.setLineWidth(0.9)
    pdf.line(left, index_heading_y - 6, right, index_heading_y - 6)

    row_height = 22
    first_row_top = index_heading_y - 12
    for index, title in enumerate(PROJECT_TITLES):
        row_top = first_row_top - index * row_height
        row_bottom = row_top - row_height + 1
        if index % 2 == 0:
            pdf.setFillColor(HexColor("#F3F6F8"))
            pdf.rect(left, row_bottom, available_width, row_height, fill=1, stroke=0)
        pdf.setFillColor(BLUE)
        pdf.setFont("Times-Bold", 9.5)
        pdf.drawString(left + 8, row_bottom + 7, f"{index + 1:02d}")
        pdf.setFillColor(NAVY)
        pdf.setFont("Times-Roman", 9.5)
        pdf.drawString(left + 38, row_bottom + 7, title)
        pdf.setFillColor(MUTED)
        pdf.setFont("Times-Roman", 9)
        pdf.drawRightString(right - 8, row_bottom + 7, f"{index + 2:02d}")

    pdf.setStrokeColor(HexColor("#D1D8E0"))
    pdf.setLineWidth(0.7)
    pdf.line(left, 42, right, 42)
    pdf.setFillColor(MUTED)
    pdf.setFont("Times-Roman", 8.5)
    pdf.drawString(left, 29, "Nandini Mehta | Software Engineering Portfolio")
    pdf.drawRightString(right, 29, f"{len(PROJECT_TITLES)} PROJECT CASE STUDIES")

    pdf.save()
    stream.seek(0)
    return stream


def make_overlay(page_width: float, page_height: float, title: str, number: int) -> BytesIO:
    """Draw corrected title, page number, and footer over an existing case study."""
    stream = BytesIO()
    pdf = canvas.Canvas(stream, pagesize=(page_width, page_height), pageCompression=1)

    # The title and number sit inside the pale case-study panel.
    pdf.setFillColor(PANEL)
    pdf.rect(50, 654, page_width - 94, 31, fill=1, stroke=0)
    pdf.rect(52, 685, 24, 19, fill=1, stroke=0)

    pdf.setFillColor(BLUE)
    pdf.setFont("Times-Roman", 10)
    pdf.drawString(56, 689, f"{number:02d}")

    max_title_width = page_width - 112
    title_size = 14.0
    while stringWidth(title, "Times-Bold", title_size) > max_title_width:
        title_size -= 0.25
    pdf.setFillColor(NAVY)
    pdf.setFont("Times-Bold", title_size)
    pdf.drawString(56, 660, title)

    # Standardize the page count in the footer across all case studies.
    pdf.setFillColor(WHITE)
    pdf.rect(page_width - 101, 30, 82, 19, fill=1, stroke=0)
    pdf.setFillColor(HexColor("#66717A"))
    pdf.setFont("Times-Roman", 8)
    pdf.drawRightString(page_width - 34, 36.5, f"Project {number:02d} / {len(PROJECT_TITLES)}")

    draw_project_gallery(pdf, page_width, number)

    pdf.save()
    stream.seek(0)
    return stream


def make_closing_overlay(page_width: float, page_height: float) -> BytesIO:
    """Remove the legacy extra-project callout from the closing profile page."""
    stream = BytesIO()
    pdf = canvas.Canvas(stream, pagesize=(page_width, page_height), pageCompression=1)

    # Replace the old standalone project callout with a compact portfolio note.
    pdf.setFillColor(WHITE)
    pdf.rect(36, 302, page_width - 72, 78, fill=1, stroke=0)
    pdf.setStrokeColor(BLUE)
    pdf.setLineWidth(1.5)
    pdf.line(41, 310, 41, 370)
    pdf.setFillColor(BLUE)
    pdf.setFont("Times-Bold", 9)
    pdf.drawString(50, 354, "PROJECTS IN ROADMAP ORDER")
    pdf.setFillColor(NAVY)
    pdf.setFont("Times-Roman", 10)
    pdf.drawString(50, 334, "11 case studies with the same displayed names and sequence as the online portfolio.")

    pdf.save()
    stream.seek(0)
    return stream


def source_page_indices(page_count: int) -> tuple[list[int], int, bool]:
    if page_count == 15:
        return ROADMAP_ORDER_IN_15_PAGE_PDF, 14, True
    if page_count == 12:
        # Already reordered: eleven projects followed by the closing profile.
        return list(range(11)), 11, False
    if page_count == 13:
        # Cover, eleven projects, and the closing profile.
        return list(range(1, 12)), 12, False
    raise ValueError(f"Expected a 15-page source PDF or a 12/13-page updated PDF; found {page_count} pages")


def build_portfolio(source_path: Path, output_path: Path) -> None:
    source = PdfReader(str(source_path))
    project_indices, closing_index, needs_project_overlays = source_page_indices(len(source.pages))
    writer = PdfWriter()
    writer.add_page(PdfReader(make_cover()).pages[0])

    for number, (page_index, title) in enumerate(zip(project_indices, PROJECT_TITLES), start=1):
        page = source.pages[page_index]
        if needs_project_overlays:
            overlay = PdfReader(
                make_overlay(float(page.mediabox.width), float(page.mediabox.height), title, number)
            ).pages[0]
            page.merge_page(overlay)
        writer.add_page(page)

    closing_page = source.pages[closing_index]
    if needs_project_overlays:
        closing_overlay = PdfReader(
            make_closing_overlay(float(closing_page.mediabox.width), float(closing_page.mediabox.height))
        ).pages[0]
        closing_page.merge_page(closing_overlay)
    writer.add_page(closing_page)

    writer.add_metadata({
        "/Title": "Nandini Mehta — Software Engineering Portfolio",
        "/Subject": "Portfolio projects in the same names and sequence as the online roadmap",
        "/Author": "Nandini Mehta",
    })

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("wb") as output:
        writer.write(output)

    result = PdfReader(str(output_path))
    if len(result.pages) != 13:
        raise RuntimeError(f"Expected 13 output pages; found {len(result.pages)}")
    for number, (page, expected_title) in enumerate(zip(result.pages[1:12], PROJECT_TITLES), start=1):
        if expected_title not in (page.extract_text() or ""):
            raise RuntimeError(f"Output project {number} is missing the expected title: {expected_title}")
    cover_text = result.pages[0].extract_text() or ""
    if "NANDINI MEHTA" not in cover_text or "Software systems built for reliability" not in cover_text:
        raise RuntimeError("The output cover page is missing the portfolio introduction")


if __name__ == "__main__":
    build_portfolio(PUBLIC_PDF, OUTPUT_PDF)
    print(f"Updated portfolio PDF: {OUTPUT_PDF}")
