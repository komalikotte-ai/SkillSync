"""Tests for bounded upload reads."""

import unittest
from io import BytesIO

from fastapi import HTTPException, UploadFile

from app.services.upload_validation import read_upload_limited


class BoundedUploadReadTests(unittest.IsolatedAsyncioTestCase):

    async def test_reads_file_at_or_below_limit(self):
        upload = UploadFile(filename="resume.pdf", file=BytesIO(b"12345"))

        self.assertEqual(
            await read_upload_limited(
                upload,
                max_bytes=5,
                error_detail="too large",
            ),
            b"12345",
        )

    async def test_rejects_file_one_byte_over_limit(self):
        upload = UploadFile(filename="resume.pdf", file=BytesIO(b"123456"))

        with self.assertRaises(HTTPException) as context:
            await read_upload_limited(
                upload,
                max_bytes=5,
                error_detail="upload exceeds limit",
            )

        self.assertEqual(context.exception.status_code, 400)
        self.assertEqual(context.exception.detail, "upload exceeds limit")

    async def test_does_not_read_unbounded_file_content(self):
        content = b"x" * 100_000
        upload = UploadFile(filename="resume.pdf", file=BytesIO(content))

        with self.assertRaises(HTTPException):
            await read_upload_limited(
                upload,
                max_bytes=32,
                error_detail="too large",
            )

        self.assertEqual(upload.file.tell(), 33)

    async def test_accepts_empty_upload_for_caller_validation(self):
        upload = UploadFile(filename="resume.pdf", file=BytesIO(b""))

        self.assertEqual(
            await read_upload_limited(
                upload,
                max_bytes=5,
                error_detail="too large",
            ),
            b"",
        )

    async def test_rejects_invalid_limit(self):
        upload = UploadFile(filename="resume.pdf", file=BytesIO(b"x"))

        with self.assertRaises(ValueError):
            await read_upload_limited(
                upload,
                max_bytes=0,
                error_detail="too large",
            )


if __name__ == "__main__":
    unittest.main()
