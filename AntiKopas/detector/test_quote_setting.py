"""The scan option changes eligibility, not model scores or ranking."""

from unittest.mock import patch
from io import BytesIO

from docx import Document as WordDocument
from reportlab.pdfgen import canvas

from django.test import SimpleTestCase

from .services.antikopas_service import analyze_antikopas
from .services.document_parser import extract_text
from .services.full_pipeline import clean_text_artifacts


class QuoteSettingTests(SimpleTestCase):
    def test_pdf_and_docx_keep_cited_quote_and_plain_paragraph(self):
        lines = ['"Temuan meningkat" (Sari, 2022).', 'Paragraf biasa membahas temuan.']
        word = WordDocument()
        for line in lines:
            word.add_paragraph(line)
        docx = BytesIO()
        word.save(docx)
        docx.seek(0)
        docx.name = 'uji.docx'

        pdf = BytesIO()
        page = canvas.Canvas(pdf)
        for index, line in enumerate(lines):
            page.drawString(60, 750 - 24 * index, line)
        page.save()
        pdf.seek(0)
        pdf.name = 'uji.pdf'

        for file in (docx, pdf):
            with self.subTest(format=file.name):
                text = clean_text_artifacts(extract_text(file))
                self.assertIn(lines[0], text)
                self.assertIn(lines[1], text)

    def test_citation_filter_can_be_disabled_without_losing_plain_paragraphs(self):
        chunks = [
            {"chunk_text": '"Temuan meningkat" (Sari, 2022).', "matches": [
                {"matched": True, "title": "Sumber A", "source_excerpt": "Temuan meningkat."},
            ]},
            {"chunk_text": "Paragraf biasa membahas temuan.", "matches": [
                {"matched": True, "title": "Sumber B", "source_excerpt": "Paragraf biasa membahas temuan."},
            ]},
        ]
        with patch("detector.services.antikopas_service.analyze_with_openalex", return_value=chunks):
            excluded = analyze_antikopas("dokumen", exclude_quotes=True)
            included = analyze_antikopas("dokumen", exclude_quotes=False)
            legacy = analyze_antikopas("dokumen")

        self.assertEqual(excluded["total_chunks"], 1)
        self.assertEqual(included["total_chunks"], 2)
        self.assertEqual(excluded["matched_chunks"], 1)
        self.assertEqual(included["matched_chunks"], 2)
        self.assertEqual(legacy["chunks"], excluded["chunks"])
        self.assertIn("Paragraf biasa", excluded["chunks"][0]["chunk_text"])
        self.assertIn("Temuan meningkat", included["chunks"][0]["chunk_text"])

    def test_source_citation_match_is_restored_when_filter_disabled(self):
        chunks = [{"chunk_text": "Paragraf biasa.", "matches": [
            {"matched": True, "title": "Sumber A", "source_excerpt": "Temuan (Sari, 2022)."},
            {"matched": True, "title": "Sumber B", "source_excerpt": "Paragraf biasa."},
        ]}]
        with patch("detector.services.antikopas_service.analyze_with_openalex", return_value=chunks):
            excluded = analyze_antikopas("dokumen", exclude_quotes=True)
            included = analyze_antikopas("dokumen", exclude_quotes=False)
        self.assertEqual(len(excluded["chunks"][0]["matches"]), 1)
        self.assertEqual(len(included["chunks"][0]["matches"]), 2)
        self.assertEqual(included["citation_stats"]["excluded_source_matches"], 0)
