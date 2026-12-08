"""Tests for the public API capabilities endpoint."""

import unittest
from fastapi.testclient import TestClient
from main import app


class CapabilitiesEndpointTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_reports_supported_formats_and_positive_limits(self):
        response = self.client.get("/capabilities")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["resume_formats"], ["pdf", "docx"])
        self.assertEqual(data["job_description_formats"], ["pdf", "txt"])
        for field in (
            "max_upload_bytes",
            "max_resume_characters",
            "max_job_description_characters",
            "max_pdf_pages",
            "max_docx_uncompressed_bytes",
        ):
            with self.subTest(field=field):
                self.assertGreater(data[field], 0)

    def test_capability_limits_match_backend_configuration(self):
        from app.core.config import MAX_UPLOAD_BYTES, MAX_PDF_PAGES
        data = self.client.get("/capabilities").json()
        self.assertEqual(data["max_upload_bytes"], MAX_UPLOAD_BYTES)
        self.assertEqual(data["max_pdf_pages"], MAX_PDF_PAGES)


if __name__ == "__main__":
    unittest.main()
