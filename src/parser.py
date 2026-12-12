"""Resume parsing: PDF -> plain text."""
from pypdf import PdfReader


def extract_text_from_pdf(file) -> str:
    """Accepts a path or a file-like object (e.g. Streamlit upload)."""
    reader = PdfReader(file)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()
