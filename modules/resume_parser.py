
import re
from pathlib import Path
from pypdf import PdfReader
from docx import Document


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\x20-\x7E\n]", " ", text)
    return text.strip()


def extract_resume_text(uploaded_file):
    filename = uploaded_file.name.lower()

    try:
        if filename.endswith(".pdf"):
            reader = PdfReader(uploaded_file)
            pages = [
                page.extract_text() or ""
                for page in reader.pages
            ]
            text = " ".join(pages)

        elif filename.endswith(".docx"):
            document = Document(uploaded_file)
            paragraphs = [
                paragraph.text
                for paragraph in document.paragraphs
            ]
            text = " ".join(paragraphs)

            for table in document.tables:
                for row in table.rows:
                    text += " " + " ".join(
                        cell.text for cell in row.cells
                    )
        else:
            raise ValueError("Only PDF and DOCX files are supported.")

        text = clean_text(text)

        if not text:
            raise ValueError(
                "No readable text found. This may be a scanned PDF."
            )

        return text

    except Exception as error:
        raise ValueError(f"Resume extraction failed: {error}")
