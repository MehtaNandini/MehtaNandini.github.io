from __future__ import annotations

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


PAGE_WIDTH, PAGE_HEIGHT = letter
BLUE = HexColor("#27679F")
DARK = HexColor("#18344D")
TEXT = HexColor("#344653")
MUTED = HexColor("#5F6D76")
PANEL = HexColor("#EEF3F7")
LINE = HexColor("#B8C9D5")
PROJECT_COUNT = 14


PROJECTS_TO_ADD = [
    {
        "kicker": "GROUNDED LANGUAGE MODELING",
        "category": "RAG AND KNOWLEDGE RETRIEVAL",
        "title": "RAG-Based LLM Application",
        "technologies": "Python | FastAPI | Streamlit | ChromaDB | SentenceTransformers | OpenAI | Ollama",
        "impact": "Built a local retrieval workflow that answers questions from uploaded files with evidence and clear grounding safeguards.",
        "bullets": [
            "Accepts PDF, TXT and Markdown files, then chunks and embeds their content.",
            "Retrieves relevant evidence from ChromaDB and returns source-linked answers.",
            "Supports hosted, local and mock language models with grounding guardrails.",
        ],
        "workflow": [
            ("INGEST", "PDF/TXT/MD"),
            ("CHUNK", "sliding windows"),
            ("RETRIEVE", "ChromaDB"),
            ("ANSWER", "provider LLM"),
            ("CITE", "source evidence"),
        ],
        "images": [
            ("rag-llm/01-dashboard.png", "Document upload and question interface"),
            ("rag-llm/02-grounded-answer.png", "Grounded answer with citations"),
            ("rag-llm/04-grounding-guardrail.png", "Guardrail when evidence is missing"),
        ],
        "callout": "Grounded answers with source evidence and explicit no-answer behavior",
        "subline": "Local embeddings | pluggable language models | cited retrieval",
    },
    {
        "kicker": "SEMANTIC DATA AND SEARCH",
        "category": "MODEL AND SEMANTIC DATA",
        "title": "Manufacturing Knowledge Graph & Semantic Search Platform",
        "technologies": "Python | FastAPI | PostgreSQL | RDF/OWL | SHACL | Qdrant | React | SPARQL",
        "impact": "Built a semantic platform that turns manufacturing documents into reviewed, validated and searchable knowledge.",
        "bullets": [
            "Extracts entities and relationships, then routes them through human review.",
            "Builds RDF/OWL graphs and validates them against SHACL constraints.",
            "Combines vector and BM25 retrieval with SPARQL and graph exploration.",
        ],
        "workflow": [
            ("INGEST", "documents"),
            ("EXTRACT", "entities"),
            ("REVIEW", "human approval"),
            ("VALIDATE", "RDF + SHACL"),
            ("QUERY", "search + SPARQL"),
        ],
        "images": [
            ("manufacturing-kg/01-dashboard.png", "Knowledge platform overview"),
            ("manufacturing-kg/03-review-workflow.png", "Human review workflow"),
            ("manufacturing-kg/08-graph-explorer.png", "Interactive graph explorer"),
        ],
        "callout": "Traceable manufacturing knowledge from source document to semantic query",
        "subline": "Human review | graph validation | hybrid semantic search",
    },
    {
        "kicker": "TOOL-USING AI SYSTEMS",
        "category": "AGENTIC APPLICATIONS",
        "title": "Agentic AI Assistant with LangGraph",
        "technologies": "Python | LangGraph | LangChain | FastAPI | Streamlit | SQLite | Pydantic",
        "impact": "Built an assistant that plans multi-step tasks, uses tools, reflects on results and retains conversational state.",
        "bullets": [
            "Plans and executes tasks with calculator, file, memory and web-search tools.",
            "Checks intermediate results and persists conversation checkpoints in SQLite.",
            "Pairs a validated FastAPI service with an interactive Streamlit interface.",
        ],
        "workflow": [
            ("PLAN", "task steps"),
            ("ACT", "select tools"),
            ("REFLECT", "check results"),
            ("REMEMBER", "SQLite state"),
            ("RESPOND", "task outcome"),
        ],
        "images": [
            ("agentic-assistant/01-dashboard.png", "Assistant workspace"),
            ("agentic-assistant/02-task-response.png", "Multi-step tool execution"),
            ("agentic-assistant/04-memory-test.png", "Stateful conversation test"),
        ],
        "callout": "Multi-step task execution with reflection and persistent memory",
        "subline": "LangGraph state machine | FastAPI service | Streamlit interface",
    },
    {
        "kicker": "APPLIED COMPUTER VISION AND ML",
        "category": "COMPUTER VISION AND MACHINE LEARNING",
        "title": "Applied Computer Vision & Machine Learning Portfolio",
        "technologies": "Python | OpenCV | MediaPipe Hands | scikit-learn | TensorFlow | Keras | Matplotlib",
        "impact": "Three completed prototypes explore real-time hand tracking, purchasing behavior and tweet sentiment.",
        "bullets": [
            "Tracks hand landmarks from webcam video with MediaPipe Hands and OpenCV.",
            "Segments basket-purchasing behavior with K-means clustering and visual reports.",
            "Classifies positive and negative tweets with a TensorFlow/Keras workflow.",
        ],
        "workflow": [
            ("CAPTURE", "webcam frames"),
            ("TRACK", "hand landmarks"),
            ("SEGMENT", "basket data"),
            ("CLASSIFY", "tweet sentiment"),
            ("VISUALIZE", "plots + samples"),
        ],
        "images": [
            ("applied-ml/01-palm-tracking.png", "MediaPipe hand landmark tracking"),
            ("applied-ml/03-delight-basket-segments.png", "Customer purchase segments"),
            ("applied-ml/05-sentiment-distribution.png", "Tweet sentiment distribution"),
        ],
        "callout": "Three applied ML studies across vision, customer data and text",
        "subline": "Real-time tracking | K-means segmentation | tweet sentiment",
    },
]


def draw_wrapped_text(
    pdf: canvas.Canvas,
    text: str,
    *,
    x: float,
    y: float,
    max_width: float,
    font: str,
    size: float,
    leading: float,
    color: HexColor = TEXT,
) -> float:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and pdf.stringWidth(candidate, font, size) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)

    pdf.setFont(font, size)
    pdf.setFillColor(color)
    for line in lines:
        pdf.drawString(x, y, line)
        y -= leading
    return y


def draw_section_heading(pdf: canvas.Canvas, text: str, y: float) -> None:
    pdf.setFillColor(BLUE)
    pdf.setFont("Times-Roman", 12)
    pdf.drawString(44, y, text)
    pdf.setStrokeColor(BLUE)
    pdf.setLineWidth(0.7)
    pdf.line(44, y - 10, 568, y - 10)


def draw_fitted_image(
    pdf: canvas.Canvas, image_path: Path, *, x: float, y: float, width: float, height: float
) -> None:
    image = ImageReader(str(image_path))
    image_width, image_height = image.getSize()
    scale = min(width / image_width, height / image_height)
    drawn_width = image_width * scale
    drawn_height = image_height * scale
    pdf.setFillColor(white)
    pdf.rect(x, y, width, height, fill=1, stroke=0)
    pdf.setStrokeColor(LINE)
    pdf.setLineWidth(0.45)
    pdf.rect(x, y, width, height, fill=0, stroke=1)
    pdf.drawImage(
        image,
        x + (width - drawn_width) / 2,
        y + (height - drawn_height) / 2,
        width=drawn_width,
        height=drawn_height,
        preserveAspectRatio=True,
        mask="auto",
    )


def create_project_page(output: Path, project: dict, number: int, screenshots: Path) -> None:
    pdf = canvas.Canvas(str(output), pagesize=letter, pageCompression=1)
    pdf.setTitle(f"{project['title']} - Portfolio Project")

    pdf.setFillColor(BLUE)
    pdf.setFont("Times-Roman", 12)
    pdf.drawString(44, 752, project["kicker"])
    pdf.setStrokeColor(BLUE)
    pdf.setLineWidth(0.7)
    pdf.line(44, 740, 568, 740)

    pdf.setFillColor(PANEL)
    pdf.rect(44, 515, 524, 201, fill=1, stroke=0)
    pdf.setFillColor(BLUE)
    pdf.rect(44, 515, 2.6, 201, fill=1, stroke=0)

    pdf.setFillColor(BLUE)
    pdf.setFont("Times-Roman", 12)
    pdf.drawString(56, 691, f"{number:02d}")
    pdf.setFillColor(DARK)
    pdf.setFont("Times-Roman", 9.5)
    pdf.drawString(84, 691, project["category"])

    title_y = draw_wrapped_text(
        pdf,
        project["title"],
        x=56,
        y=665,
        max_width=495,
        font="Times-Roman",
        size=14.5,
        leading=16,
        color=DARK,
    )

    tech_y = title_y - 4
    pdf.setFillColor(TEXT)
    pdf.setFont("Times-Bold", 7.4)
    pdf.drawString(56, tech_y, "Technologies:")
    tech_end_y = draw_wrapped_text(
        pdf,
        project["technologies"],
        x=106,
        y=tech_y,
        max_width=450,
        font="Times-Roman",
        size=7.4,
        leading=8.5,
    )

    impact_y = tech_end_y - 6
    pdf.setFont("Times-Bold", 7.6)
    pdf.drawString(56, impact_y, "Impact:")
    impact_end_y = draw_wrapped_text(
        pdf,
        project["impact"],
        x=88,
        y=impact_y,
        max_width=458,
        font="Times-Roman",
        size=7.6,
        leading=9,
    )

    bullet_y = impact_end_y - 5
    for bullet in project["bullets"]:
        pdf.setFillColor(TEXT)
        pdf.setFont("Times-Roman", 7.5)
        pdf.drawString(58, bullet_y, "-")
        bullet_y = draw_wrapped_text(
            pdf,
            bullet,
            x=68,
            y=bullet_y,
            max_width=480,
            font="Times-Roman",
            size=7.5,
            leading=8.5,
        ) - 2
    if bullet_y < 520:
        raise ValueError(f"Project description overflows the summary card: {project['title']}")

    draw_section_heading(pdf, "PLATFORM WORKFLOW", 492)
    box_y, box_h, box_w, gap = 426, 42, 96, 10
    for index, (title, detail) in enumerate(project["workflow"]):
        box_x = 44 + index * (box_w + gap)
        pdf.setFillColor(PANEL)
        pdf.roundRect(box_x, box_y, box_w, box_h, 4, fill=1, stroke=0)
        pdf.setFillColor(DARK)
        pdf.setFont("Times-Roman", 8)
        pdf.drawCentredString(box_x + box_w / 2, box_y + 25, title)
        pdf.setFillColor(MUTED)
        pdf.setFont("Times-Roman", 6.8)
        pdf.drawCentredString(box_x + box_w / 2, box_y + 11, detail)
        if index < len(project["workflow"]) - 1:
            pdf.setFillColor(BLUE)
            pdf.setFont("Times-Roman", 10)
            pdf.drawCentredString(box_x + box_w + gap / 2, box_y + 21, ">")

    draw_section_heading(pdf, "WORKING PRODUCT", 397)
    image_y, image_h, image_w = 225, 146, 168
    for index, (filename, caption) in enumerate(project["images"]):
        image_x = 44 + index * 178
        draw_fitted_image(
            pdf,
            screenshots / filename,
            x=image_x,
            y=image_y,
            width=image_w,
            height=image_h,
        )
        pdf.setFillColor(DARK)
        pdf.setFont("Times-Roman", 7.4)
        pdf.drawCentredString(image_x + image_w / 2, 211, caption)

    pdf.setFillColor(PANEL)
    pdf.roundRect(44, 132, 524, 54, 4, fill=1, stroke=0)
    pdf.setFillColor(DARK)
    pdf.setFont("Times-Roman", 9.2)
    pdf.drawString(56, 165, project["callout"])
    pdf.setFillColor(MUTED)
    pdf.setFont("Times-Roman", 7.5)
    pdf.drawString(56, 147, project["subline"])

    pdf.setStrokeColor(LINE)
    pdf.setLineWidth(0.55)
    pdf.line(44, 55, 568, 55)
    pdf.setFillColor(MUTED)
    pdf.setFont("Times-Roman", 7.5)
    pdf.drawString(44, 39, "Nandini Mehta | Software Engineering Portfolio")
    pdf.drawRightString(568, 39, f"Project {number:02d} / {PROJECT_COUNT}")
    pdf.showPage()
    pdf.save()


def footer_overlay(project_number: int) -> PdfReader:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setFillColor(white)
    pdf.rect(500, 28, 76, 24, fill=1, stroke=0)
    pdf.setFillColor(MUTED)
    pdf.setFont("Times-Roman", 7.5)
    pdf.drawRightString(568, 37.4, f"Project {project_number:02d} / {PROJECT_COUNT}")
    pdf.save()
    buffer.seek(0)
    return PdfReader(buffer)


def build_portfolio(source: Path, output: Path, screenshots: Path, working_dir: Path) -> None:
    working_dir.mkdir(parents=True, exist_ok=True)
    reader = PdfReader(str(source))
    if len(reader.pages) not in (11, 15):
        raise ValueError(
            f"Expected the 11-page source or 15-page updated portfolio, found {len(reader.pages)} pages"
        )

    base_projects = reader.pages[:10]
    closing_page = reader.pages[-1]
    writer = PdfWriter()
    for index, page in enumerate(base_projects, start=1):
        page.merge_page(footer_overlay(index).pages[0], over=True)
        writer.add_page(page)

    for index, project in enumerate(PROJECTS_TO_ADD, start=11):
        project_page = working_dir / f"project-{index:02d}.pdf"
        create_project_page(project_page, project, index, screenshots)
        writer.add_page(PdfReader(str(project_page)).pages[0])

    writer.add_page(closing_page)
    metadata = {key: str(value) for key, value in (reader.metadata or {}).items() if value}
    metadata["/Title"] = "Nandini Mehta - Software Engineering Portfolio"
    metadata["/Subject"] = "Software engineering, data systems, enterprise AI, energy ML and applied AI projects"
    metadata["/Author"] = "Nandini Mehta"
    writer.add_metadata(metadata)

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as stream:
        writer.write(stream)

    verified = PdfReader(str(output))
    if len(verified.pages) != 15:
        raise ValueError(f"Expected 15 output pages, found {len(verified.pages)}")
    all_text = "\n".join(page.extract_text() or "" for page in verified.pages)
    for project in PROJECTS_TO_ADD:
        if project["title"] not in all_text:
            raise ValueError(f"Updated PDF is missing project text: {project['title']}")


if __name__ == "__main__":
    workspace = Path(__file__).resolve().parents[1]
    build_portfolio(
        source=workspace / "public" / "Nandini_Mehta_Portfolio.pdf",
        output=workspace / "output" / "pdf" / "NandiniMehta_Portfolio_All_Projects.pdf",
        screenshots=workspace / "public" / "projects",
        working_dir=workspace / "tmp" / "pdfs" / "all-projects",
    )
