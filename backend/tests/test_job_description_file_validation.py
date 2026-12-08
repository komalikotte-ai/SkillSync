"""Tests for job-description file validation and decoding."""

import unittest
from io import BytesIO
from fastapi import HTTPException, UploadFile
from app.services.text_extraction import read_job_description_file


class JobDescriptionFileValidationTests(unittest.IsolatedAsyncioTestCase):
    async def test_reads_utf8_text_file(self):
        upload = UploadFile(filename="role.txt", file=BytesIO(b"Python engineer"))
        self.assertEqual(await read_job_description_file(upload), "Python engineer")

    async def test_reads_utf16_text_file(self):
        upload = UploadFile(filename="role.txt", file=BytesIO("Data analyst".encode("utf-16")))
        self.assertEqual(await read_job_description_file(upload), "Data analyst")

    async def test_rejects_unsupported_extension(self):
        upload = UploadFile(filename="role.docx", file=BytesIO(b"content"))
        with self.assertRaises(HTTPException) as context:
            await read_job_description_file(upload)
        self.assertEqual(context.exception.status_code, 400)
        self.assertIn("PDF or TXT", context.exception.detail)

    async def test_rejects_empty_text_file(self):
        upload = UploadFile(filename="role.txt", file=BytesIO(b""))
        with self.assertRaises(HTTPException) as context:
            await read_job_description_file(upload)
        self.assertEqual(context.exception.status_code, 400)
        self.assertIn("empty", context.exception.detail)

    async def test_rejects_pdf_with_invalid_signature(self):
        upload = UploadFile(filename="role.pdf", file=BytesIO(b"not a pdf"))
        with self.assertRaises(HTTPException) as context:
            await read_job_description_file(upload)
        self.assertEqual(context.exception.status_code, 400)
        self.assertIn("valid PDF", context.exception.detail)


if __name__ == "__main__":
    unittest.main()
