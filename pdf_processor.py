import re
from pypdf import PdfReader


def extract_text_from_pdf(uploaded_file):
    """Extract text from an uploaded PDF page by page."""

    reader = PdfReader(uploaded_file)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "page": page_number,
                "text": text
            })

    return pages


def split_text_into_chunks(pages, chunk_size=500, overlap=100):
    """Split PDF text into smaller overlapping chunks."""

    chunks = []

    for page_data in pages:

        text = re.sub(r"\s+", " ", page_data["text"]).strip()

        if not text:
            continue

        start = 0

        while start < len(text):

            end = start + chunk_size

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "page": page_data["page"]
                })

            if end >= len(text):
                break

            start = end - overlap

    return chunks