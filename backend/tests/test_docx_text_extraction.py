"""Tests for DOCX text extraction beyond the main document body."""

import unittest
from io import BytesIO

from docx import Document

from app.services.text_extraction import extract_docx_text


def build_docx(with_header=False, with_footer=False):
    document = Document()
    document.add_paragraph("Resume body content")

    if with_header:
        document.sections[0].header.paragraphs[0].text = (
            "candidate@example.com | +91 9876543210"
        )

    if with_footer:
        document.sections[0].footer.paragraphs[0].text = (
            "Portfolio: example.dev"
        )

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


class DOCXTextExtractionTests(unittest.TestCase):

    def test_extracts_main_document_body(self):
        result = extract_docx_text(build_docx())

        self.assertIn("Resume body content", result)

    def test_extracts_header_contact_information(self):
        result = extract_docx_text(build_docx(with_header=True))

        self.assertIn("candidate@example.com", result)
        self.assertIn("+91 9876543210", result)

    def test_extracts_footer_content(self):
        result = extract_docx_text(build_docx(with_footer=True))

        self.assertIn("Portfolio: example.dev", result)

    def test_extracts_body_header_and_footer_together(self):
        result = extract_docx_text(
            build_docx(with_header=True, with_footer=True)
        )

        self.assertIn("Resume body content", result)
        self.assertIn("candidate@example.com", result)
        self.assertIn("Portfolio: example.dev", result)


if __name__ == "__main__":
    unittest.main()
