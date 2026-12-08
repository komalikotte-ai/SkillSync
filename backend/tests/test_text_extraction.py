"""Tests for PDF text extraction."""

import unittest
from unittest.mock import patch

import pymupdf
from fastapi import HTTPException

from app.services.text_extraction import extract_pdf_text, normalize_extracted_text


def create_pdf(page_texts=None, positioned_text=None):
    document = pymupdf.open()

    if positioned_text:
        page = document.new_page()
        for text, y_position in positioned_text:
            page.insert_text((72, y_position), text)

    for text in page_texts or []:
        page = document.new_page()
        if text:
            page.insert_text((72, 72), text)

    pdf_bytes = document.tobytes()
    document.close()
    return pdf_bytes


class PDFTextExtractionTests(unittest.TestCase):

    def test_normalizes_pasted_job_description_text(self):
        self.assertEqual(
            normalize_extracted_text("  Python\u00a0developer\r\n\u200bwith APIs  "),
            "Python developer\nwith APIs",
        )

    def test_extracts_text_from_multiple_pages(self):
        pdf_bytes = create_pdf(
            page_texts=["First page content", "Second page content"]
        )
        result = extract_pdf_text(pdf_bytes)

        self.assertIn("First page content", result)
        self.assertIn("Second page content", result)
        self.assertLess(
            result.index("First page content"),
            result.index("Second page content")
        )

    def test_preserves_page_boundaries_between_pages(self):
        pdf_bytes = create_pdf(page_texts=["First page", "Second page"])
        result = extract_pdf_text(pdf_bytes)
        self.assertIn("--- PAGE BREAK ---", result)
        self.assertLess(result.index("First page"), result.index("Second page"))

    def test_sorts_text_into_reading_order(self):
        pdf_bytes = create_pdf(
            positioned_text=[
                ("Second line", 120),
                ("First line", 60),
            ]
        )
        result = extract_pdf_text(pdf_bytes)

        self.assertLess(
            result.index("First line"),
            result.index("Second line")
        )

    def test_normalizes_non_breaking_spaces(self):
        pdf_bytes = create_pdf(
            page_texts=["Python\u00a0and\u00a0Java"]
        )
        result = extract_pdf_text(pdf_bytes)

        self.assertIn("Python and Java", result)

    def test_rejects_pdf_above_configured_page_limit(self):
        pdf_bytes = create_pdf(
            page_texts=["First page", "Second page", "Third page"]
        )
        with patch("app.services.text_extraction.MAX_PDF_PAGES", 2):
            with self.assertRaises(HTTPException) as context:
                extract_pdf_text(pdf_bytes)

        self.assertEqual(context.exception.status_code, 400)
        self.assertIn("maximum supported page count of 2", context.exception.detail)

    def test_accepts_pdf_at_configured_page_limit(self):
        pdf_bytes = create_pdf(page_texts=["First page", "Second page"])
        with patch("app.services.text_extraction.MAX_PDF_PAGES", 2):
            result = extract_pdf_text(pdf_bytes)

        self.assertIn("First page", result)
        self.assertIn("Second page", result)

    def test_rejects_invalid_pdf_bytes(self):
        with self.assertRaises(HTTPException) as context:
            extract_pdf_text(b"this is not a PDF")

        self.assertEqual(context.exception.status_code, 400)

    def test_rejects_pdf_without_selectable_text(self):
        pdf_bytes = create_pdf(page_texts=[""])

        with self.assertRaises(HTTPException) as context:
            extract_pdf_text(pdf_bytes)

        self.assertEqual(context.exception.status_code, 400)
        self.assertIn("No selectable text", context.exception.detail)


if __name__ == "__main__":
    unittest.main()
