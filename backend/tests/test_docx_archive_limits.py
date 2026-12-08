"""Tests for DOCX archive expansion limits."""

import unittest
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile
from unittest.mock import patch

from docx import Document
from fastapi import HTTPException

from app.services.text_extraction import extract_docx_text


def create_docx():
    document = Document()
    document.add_paragraph("Resume body content")
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


class DOCXArchiveLimitTests(unittest.TestCase):

    def test_rejects_archive_that_expands_beyond_limit(self):
        archive_buffer = BytesIO()
        with ZipFile(archive_buffer, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("large-payload.txt", "x" * 4096)

        with patch(
            "app.services.text_extraction.MAX_DOCX_UNCOMPRESSED_BYTES",
            1024,
        ):
            with self.assertRaises(HTTPException) as context:
                extract_docx_text(archive_buffer.getvalue())

        self.assertEqual(context.exception.status_code, 400)
        self.assertIn("expands beyond", context.exception.detail)

    def test_accepts_archive_at_uncompressed_size_limit(self):
        docx_bytes = create_docx()
        with ZipFile(BytesIO(docx_bytes)) as archive:
            expanded_size = sum(item.file_size for item in archive.infolist())

        with patch(
            "app.services.text_extraction.MAX_DOCX_UNCOMPRESSED_BYTES",
            expanded_size,
        ):
            result = extract_docx_text(docx_bytes)

        self.assertIn("Resume body content", result)


if __name__ == "__main__":
    unittest.main()
