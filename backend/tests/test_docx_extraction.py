
"""Tests for DOCX resume text extraction."""

import unittest
from io import BytesIO

from docx import Document
from fastapi import HTTPException

from app.services.text_extraction import extract_docx_text


def create_docx(paragraphs=None, table_rows=None):
    """Create an in-memory DOCX document for testing."""
    document = Document()

    for text in paragraphs or []:
        document.add_paragraph(text)

    if table_rows:
        table = document.add_table(
            rows=0,
            cols=len(table_rows[0])
        )

        for row_values in table_rows:
            cells = table.add_row().cells

            for index, value in enumerate(row_values):
                cells[index].text = value

    buffer = BytesIO()
    document.save(buffer)

    return buffer.getvalue()


class DOCXTextExtractionTests(unittest.TestCase):

    def test_extracts_paragraph_text(self):
        docx_bytes = create_docx(
            paragraphs=[
                "Komali Kotte",
                "Python Developer",
                "Experience in machine learning",
            ]
        )

        result = extract_docx_text(docx_bytes)

        self.assertIn("Komali Kotte", result)
        self.assertIn("Python Developer", result)
        self.assertIn("Experience in machine learning", result)

    def test_extracts_table_content(self):
        docx_bytes = create_docx(
            paragraphs=["Technical Skills"],
            table_rows=[
                ["Skill", "Level"],
                ["Python", "Intermediate"],
                ["Java", "Beginner"],
            ]
        )

        result = extract_docx_text(docx_bytes)

        self.assertIn("Technical Skills", result)
        self.assertIn("Python", result)
        self.assertIn("Intermediate", result)
        self.assertIn("Java", result)
        self.assertIn("Beginner", result)

    def test_preserves_paragraph_and_table_order(self):
        docx_bytes = create_docx(
            paragraphs=["Education"],
            table_rows=[["Bachelor of Technology", "2023-2027"]]
        )

        # Add another paragraph after the table to check document order.
        document = Document(BytesIO(docx_bytes))
        document.add_paragraph("Projects")
        buffer = BytesIO()
        document.save(buffer)

        result = extract_docx_text(buffer.getvalue())

        self.assertLess(
            result.index("Education"),
            result.index("Bachelor of Technology")
        )
        self.assertLess(
            result.index("Bachelor of Technology"),
            result.index("Projects")
        )

    def test_normalizes_unicode_and_whitespace(self):
        docx_bytes = create_docx(
            paragraphs=["Python\u00a0and\u00a0Java"]
        )

        result = extract_docx_text(docx_bytes)

        self.assertIn("Python and Java", result)

    def test_rejects_invalid_docx_bytes(self):
        with self.assertRaises(HTTPException) as context:
            extract_docx_text(b"this is not a DOCX file")

        self.assertEqual(context.exception.status_code, 400)

    def test_rejects_docx_without_readable_text(self):
        docx_bytes = create_docx()

        with self.assertRaises(HTTPException) as context:
            extract_docx_text(docx_bytes)

        self.assertEqual(context.exception.status_code, 400)
        self.assertIn("No readable text", context.exception.detail)


if __name__ == "__main__":
    unittest.main()
