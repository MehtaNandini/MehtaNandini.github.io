#!/usr/bin/env python3
"""Reorder the portfolio PDF to match the projects shown on the website."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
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


def source_page_indices(page_count: int) -> tuple[list[int], int]:
    if page_count == 15:
        return ROADMAP_ORDER_IN_15_PAGE_PDF, 14
    if page_count == 12:
        # Already reordered: eleven projects followed by the closing profile.
        return list(range(11)), 11
    raise ValueError(f"Expected a 15-page source PDF or a 12-page updated PDF; found {page_count} pages")


def build_portfolio(source_path: Path, output_path: Path) -> None:
    source = PdfReader(str(source_path))
    project_indices, closing_index = source_page_indices(len(source.pages))
    writer = PdfWriter()

    for number, (page_index, title) in enumerate(zip(project_indices, PROJECT_TITLES), start=1):
        page = source.pages[page_index]
        overlay = PdfReader(make_overlay(float(page.mediabox.width), float(page.mediabox.height), title, number)).pages[0]
        page.merge_page(overlay)
        writer.add_page(page)

    closing_page = source.pages[closing_index]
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
    if len(result.pages) != 12:
        raise RuntimeError(f"Expected 12 output pages; found {len(result.pages)}")
    for number, (page, expected_title) in enumerate(zip(result.pages, PROJECT_TITLES), start=1):
        if expected_title not in (page.extract_text() or ""):
            raise RuntimeError(f"Output project {number} is missing the expected title: {expected_title}")


if __name__ == "__main__":
    build_portfolio(PUBLIC_PDF, OUTPUT_PDF)
    print(f"Updated portfolio PDF: {OUTPUT_PDF}")
