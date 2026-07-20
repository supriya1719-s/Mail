from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak


def generate_pdf(input_path: Path, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(output_path), pagesize=letter)
    styles = getSampleStyleSheet()
    normal = styles["Normal"]
    normal.fontName = "Helvetica"
    normal.fontSize = 10
    normal.leading = 12

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=18,
        textColor=colors.HexColor("#0F4C81"),
        spaceAfter=10,
    )
    heading_style = ParagraphStyle(
        "HeadingStyle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=14,
        textColor=colors.HexColor("#0F4C81"),
        spaceAfter=6,
        spaceBefore=8,
    )

    content = []
    lines = input_path.read_text(encoding="utf-8").splitlines()
    current_section = None

    for line in lines:
        stripped = line.strip()
        if not stripped:
            if content and not isinstance(content[-1], Spacer):
                content.append(Spacer(1, 6))
            continue

        if stripped.startswith("Professional Summary"):
            current_section = "summary"
            content.append(Paragraph(stripped, heading_style))
        elif stripped.startswith("Technical Skills"):
            current_section = "skills"
            content.append(Paragraph(stripped, heading_style))
        elif stripped.startswith("Professional Experience"):
            current_section = "experience"
            content.append(Paragraph(stripped, heading_style))
        elif stripped.startswith("Certifications"):
            current_section = "certifications"
            content.append(Paragraph(stripped, heading_style))
        elif stripped.startswith("Education"):
            current_section = "education"
            content.append(Paragraph(stripped, heading_style))
        elif stripped.startswith("Supriya Singh"):
            content.append(Paragraph(stripped, title_style))
        elif stripped.startswith("+91-") or stripped.startswith("Pune,"):
            content.append(Paragraph(stripped, normal))
        elif stripped.startswith("- ") or stripped.startswith("•"):
            content.append(Paragraph(stripped, normal))
        else:
            content.append(Paragraph(stripped, normal))

    doc.build(content)


if __name__ == "__main__":
    input_path = Path("resume/Supriya_Singh_Resume.txt")
    output_path = Path("resume/Supriya_Singh_Resume.pdf")
    generate_pdf(input_path, output_path)
    print(f"PDF generated: {output_path}")
