"""Page-aware PDF cleanup must not remove scientific content."""

from io import BytesIO

from django.test import SimpleTestCase
from docx import Document
from reportlab.pdfgen import canvas

from .services.document_parser import extract_text


class DocumentMarginTests(SimpleTestCase):
    def test_repeated_pdf_margins_are_removed_without_losing_research_values(self):
        stream = BytesIO()
        pdf = canvas.Canvas(stream)
        for page in range(1, 4):
            pdf.drawString(40, 800, f"AntiKopas - Dokumen Uji Semantik Halaman {page}")
            pdf.drawString(40, 765, f"Hasil penelitian menunjukkan kenaikan 20% pada {page} kg sampel (Sari, 2024).")
            pdf.drawString(40, 740, "Pernyataan ini tidak berlaku untuk seluruh populasi.")
            pdf.drawString(40, 35, "Naskah akademik - arsip penelitian")
            pdf.drawString(550, 20, str(page))
            pdf.showPage()
        pdf.save()
        stream.seek(0)
        stream.name = "uji.pdf"

        result = extract_text(stream)
        self.assertNotIn("Dokumen Uji Semantik Halaman", result)
        self.assertNotIn("Naskah akademik - arsip penelitian", result)
        self.assertEqual(result.count("kenaikan 20%"), 3)
        self.assertEqual(result.count("(Sari, 2024)"), 3)
        self.assertEqual(result.count("tidak berlaku"), 3)

    def test_docx_paragraphs_and_table_numbers_remain(self):
        document = Document()
        document.add_paragraph("Temuan meningkat 20% pada 3 kg sampel (Sari, 2024).")
        table = document.add_table(rows=1, cols=2)
        table.cell(0, 0).text = "Populasi"
        table.cell(0, 1).text = "120 mahasiswa"
        stream = BytesIO()
        document.save(stream)
        stream.seek(0)
        stream.name = "uji.docx"

        result = extract_text(stream)
        self.assertIn("20%", result)
        self.assertIn("3 kg", result)
        self.assertIn("(Sari, 2024)", result)
        self.assertIn("120 mahasiswa", result)
