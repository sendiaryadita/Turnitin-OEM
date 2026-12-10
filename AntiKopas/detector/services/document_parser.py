import re
from collections import Counter

from pypdf import PdfReader
from docx import Document

from .structural_text import strip_structural_headings


def _remove_repeated_page_margins(pages):
    """Remove only repeated lines at page edges; never inspect body paragraphs."""
    lines_by_page = [[line for line in page.splitlines() if line.strip()] for page in pages]
    if len(lines_by_page) < 2:
        return pages

    def key(line):
        value = " ".join(line.casefold().split())
        value = re.sub(r"\b(?:halaman|page)\s*\d+\b", "halaman #", value)
        return value

    edge_counts = Counter()
    for lines in lines_by_page:
        if len(lines) < 3:
            continue
        edge_counts.update({key(line) for line in lines[:2] + lines[-2:]
                            if len(line.strip()) <= 140
                            and not line.rstrip().endswith((".", "!", "?"))})
    repeated = {value for value, count in edge_counts.items()
                if len(value) >= 8 and count >= 2 and count * 2 >= len(pages)}
    cleaned = []
    for lines in lines_by_page:
        if len(lines) < 3:
            cleaned.append("\n".join(lines))
            continue
        last = len(lines) - 1
        kept = [line for index, line in enumerate(lines)
                if not ((index < 2 or index >= last - 1)
                        and (key(line) in repeated or
                             (index >= last - 1 and re.fullmatch(r"\s*\d+\s*", line))))]
        cleaned.append("\n".join(kept))
    return cleaned


def extract_text_from_pdf(file):
    """
    Mengambil teks dari file PDF.
    """

    reader = PdfReader(file)
    if len(reader.pages) > 500:
        raise ValueError("PDF memiliki terlalu banyak halaman.")

    text = []
    total_characters = 0

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text.append(page_text)
            total_characters += len(page_text)
        if total_characters > 2_000_000:
            raise ValueError("Teks PDF terlalu panjang untuk dianalisis.")

    cleaned, _ = strip_structural_headings("\n".join(_remove_repeated_page_margins(text)))
    return cleaned


def extract_text_from_docx(file):
    """
    Mengambil teks dari file DOCX.
    """

    document = Document(file)

    paragraphs = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            style = str(paragraph.style.name or "").casefold()
            if any(label in style for label in ("heading", "title", "judul")):
                cleaned, identified = strip_structural_headings(paragraph.text)
                if identified:
                    if cleaned:
                        paragraphs.append(cleaned)
                    continue
                if not any(mark in paragraph.text for mark in ".!?;"):
                    continue
            cleaned, _ = strip_structural_headings(paragraph.text)
            if cleaned:
                paragraphs.append(cleaned)

    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                paragraphs.append(" | ".join(cells))

    return "\n".join(paragraphs)


def extract_text(file):
    """
    Memilih parser berdasarkan ekstensi file.
    """

    filename = file.name.lower()

    if filename.endswith(".pdf"):
        return extract_text_from_pdf(file)

    if filename.endswith(".docx"):
        return extract_text_from_docx(file)

    raise ValueError(
        "Format file tidak didukung. Gunakan PDF atau DOCX."
    )
