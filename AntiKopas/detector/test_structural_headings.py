"""Headings are excluded before comparison without damaging narrative text."""

from io import BytesIO

from django.test import SimpleTestCase
from docx import Document
from reportlab.pdfgen import canvas

from .services.document_parser import extract_text
from .services.openalex import extract_pdf_fulltext
from .services.structural_text import strip_structural_headings


class StructuralHeadingTests(SimpleTestCase):
    def test_labels_chapters_and_inline_headings_keep_body(self):
        text = "\n".join([
            "Naskah Akademik Penggunaan AI",
            "BAB II TINJAUAN PUSTAKA",
            "1.2. Metode Penelitian",
            "2. Penggunaan AI secara Bertanggung Jawab Walaupun teknologi membantu, evaluasi kritis tetap diperlukan.",
            "PENDAHULUAN",
            "ABSTRAK Penelitian ini menemukan kenaikan 20% pada 3 kg sampel (Sari, 2024).",
            "Penggunaan AI secara Bertanggung Jawab Walaupun memberikan berbagai kemudahan, penggunaan AI juga memiliki risiko terhadap proses pembelajaran.",
            "KESIMPULAN DAN SARAN AI memiliki potensi luar biasa untuk membantu mengembangkan berpikir kritis mahasiswa.",
        ])
        cleaned, count = strip_structural_headings(text, title="Naskah Akademik Penggunaan AI")
        self.assertGreaterEqual(count, 6)
        self.assertNotIn("BAB II", cleaned)
        self.assertNotIn("PENDAHULUAN", cleaned)
        self.assertNotIn("Bertanggung Jawab", cleaned)
        self.assertIn("Walaupun memberikan berbagai kemudahan", cleaned)
        self.assertIn("Walaupun teknologi membantu, evaluasi kritis tetap diperlukan.", cleaned)
        self.assertIn("AI memiliki potensi luar biasa", cleaned)
        self.assertIn("kenaikan 20% pada 3 kg sampel (Sari, 2024)", cleaned)

    def test_acronyms_statistics_and_numbered_findings_are_not_headings(self):
        text = "\n".join([
            "AI CPU TCP/IP",
            "1. Penelitian menemukan kenaikan 20% pada 3 kg sampel.",
            "Nilai p = 0,03 tidak menunjukkan efek pada seluruh populasi.",
            "Metode ini memiliki hasil yang berbeda pada kelompok kontrol.",
            "Kesimpulan ini tidak berlaku bagi seluruh populasi.",
        ])
        cleaned, count = strip_structural_headings(text)
        self.assertEqual(count, 0)
        self.assertEqual(cleaned, text)

    def test_publication_title_is_removed_from_evidence_only(self):
        title = "Peran AI dalam Pembelajaran Akademik"
        cleaned, count = strip_structural_headings(
            title + "\nPenelitian membahas kemampuan mahasiswa secara kritis.", title=title,
        )
        self.assertEqual(count, 1)
        self.assertEqual(cleaned, "Penelitian membahas kemampuan mahasiswa secara kritis.")
        self.assertEqual(title, "Peran AI dalam Pembelajaran Akademik")

    def test_pdf_heading_and_abstract_label_do_not_enter_extracted_text(self):
        stream = BytesIO()
        pdf = canvas.Canvas(stream)
        pdf.drawString(40, 790, "Penggunaan AI secara Bertanggung Jawab")
        pdf.drawString(40, 760, "ABSTRAK Penelitian ini menemukan kenaikan 20% pada mahasiswa.")
        pdf.drawString(40, 735, "KESIMPULAN DAN SARAN AI membantu mahasiswa belajar secara mandiri.")
        pdf.drawString(40, 710, "AI CPU TCP/IP digunakan sebagai istilah ilmiah.")
        pdf.save()
        stream.seek(0)
        stream.name = "uji.pdf"
        result = extract_text(stream)
        self.assertNotIn("Bertanggung Jawab", result)
        self.assertNotIn("KESIMPULAN DAN SARAN", result)
        self.assertIn("Penelitian ini menemukan kenaikan 20%", result)
        self.assertIn("AI membantu mahasiswa", result)
        self.assertIn("AI CPU TCP/IP", result)

    def test_docx_heading_style_and_table_content(self):
        document = Document()
        document.add_heading("Penggunaan AI secara Bertanggung Jawab", level=2)
        document.add_paragraph("Walaupun memberi kemudahan, penggunaan AI memiliki risiko.")
        document.add_paragraph("ABSTRAK Kajian ini melibatkan 120 mahasiswa (Sari, 2024).")
        table = document.add_table(rows=1, cols=2)
        table.cell(0, 0).text = "Hasil"
        table.cell(0, 1).text = "20% pada 3 kg sampel"
        stream = BytesIO()
        document.save(stream)
        stream.seek(0)
        stream.name = "uji.docx"
        result = extract_text(stream)
        self.assertNotIn("Bertanggung Jawab", result)
        self.assertIn("Walaupun memberi kemudahan", result)
        self.assertIn("120 mahasiswa (Sari, 2024)", result)
        self.assertIn("20% pada 3 kg sampel", result)

    def test_source_fulltext_pdf_removes_repeated_identity_and_keeps_abstract(self):
        stream = BytesIO()
        pdf = canvas.Canvas(stream)
        narrative = "Kajian membandingkan penggunaan AI pada mahasiswa dan menemukan hasil berbeda pada kelompok kontrol."
        for page in range(2):
            pdf.drawString(40, 800, "JURNAL PENDIDIKAN AKADEMIK")
            pdf.drawString(40, 770, "ABSTRAK " + narrative)
            for line in range(8):
                pdf.drawString(40, 735 - line * 25, narrative)
            pdf.drawString(40, 35, "JURNAL PENDIDIKAN AKADEMIK")
            pdf.drawString(40, 20, str(page + 1))
            pdf.showPage()
        pdf.save()
        result = extract_pdf_fulltext(stream.getvalue())
        self.assertIsNotNone(result)
        self.assertNotIn("JURNAL PENDIDIKAN AKADEMIK", result["text"])
        self.assertNotIn("ABSTRAK", result["text"])
        self.assertIn("Kajian membandingkan penggunaan AI", result["text"])
