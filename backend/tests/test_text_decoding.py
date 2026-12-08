"""Tests for job-description text encoding support."""

import unittest
from codecs import BOM_UTF16_BE, BOM_UTF16_LE, BOM_UTF8

from fastapi import HTTPException

from app.services.text_decoding import decode_job_description_text


class JobDescriptionTextDecodingTests(unittest.TestCase):

    def test_decodes_plain_utf8(self):
        self.assertEqual(
            decode_job_description_text("Python developer".encode("utf-8")),
            "Python developer",
        )

    def test_decodes_utf8_with_bom(self):
        self.assertEqual(
            decode_job_description_text(BOM_UTF8 + "Data analyst".encode("utf-8")),
            "Data analyst",
        )

    def test_decodes_utf16_little_endian(self):
        content = "Python developer".encode("utf-16-le")
        self.assertEqual(
            decode_job_description_text(BOM_UTF16_LE + content),
            "Python developer",
        )

    def test_decodes_utf16_big_endian(self):
        content = "Data engineer".encode("utf-16-be")
        self.assertEqual(
            decode_job_description_text(BOM_UTF16_BE + content),
            "Data engineer",
        )

    def test_decodes_utf32_little_endian(self):
        self.assertEqual(
            decode_job_description_text("Data scientist".encode("utf-32")),
            "Data scientist",
        )

    def test_decodes_utf32_big_endian(self):
        content = bytes.fromhex("0000feff") + "Data engineer".encode("utf-32-be")
        self.assertEqual(decode_job_description_text(content), "Data engineer")

    def test_preserves_normal_text_whitespace_controls(self):
        self.assertEqual(decode_job_description_text(b"Python\\tdeveloper\\r\\nAPI work"), "Python\\tdeveloper\\r\\nAPI work")

    def test_rejects_binary_like_control_characters(self):
        with self.assertRaises(HTTPException):
            decode_job_description_text(bytes([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]) * 4)

    def test_rejects_unsupported_binary_content(self):
        with self.assertRaises(HTTPException) as context:
            decode_job_description_text(b"\xff\xfe\x00")

        self.assertEqual(context.exception.status_code, 400)
        self.assertIn("UTF-8, UTF-16, or UTF-32", context.exception.detail)


if __name__ == "__main__":
    unittest.main()
