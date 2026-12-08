from io import BytesIO

import pdfplumber
from docx import Document


def extract_text_from_pdf(contents: bytes) -> str:
    with pdfplumber.open(BytesIO(contents)) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages).strip()


def extract_text_from_docx(contents: bytes) -> str:
    doc = Document(BytesIO(contents))
    paragraphs = [paragraph.text for paragraph in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            paragraphs.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(paragraphs).strip()
