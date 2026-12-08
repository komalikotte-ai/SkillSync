"""API-level validation tests for malformed and oversized uploads."""

import unittest
from io import BytesIO
from unittest.mock import patch

from docx import Document
from fastapi.testclient import TestClient

from main import app


def create_docx():
    document = Document()
    document.add_paragraph("Python developer with SQL experience")
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


class AnalysisAPIValidationTests(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.resume = (
            "resume.docx",
            create_docx(),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    @patch("app.api.routes.analysis.analyze_match")
    def test_rejects_unsupported_resume_extension(self, mock_analyze):
        response = self.client.post(
            "/analyze",
            files={"resume": ("resume.txt", b"plain text", "text/plain")},
            data={"job_description": "Python developer"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("PDF or DOCX", response.json()["detail"])
        mock_analyze.assert_not_called()

    @patch("app.api.routes.analysis.analyze_match")
    def test_rejects_empty_resume(self, mock_analyze):
        response = self.client.post(
            "/analyze",
            files={"resume": ("resume.pdf", b"", "application/pdf")},
            data={"job_description": "Python developer"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "The resume file is empty.")
        mock_analyze.assert_not_called()

    @patch("app.api.routes.analysis.analyze_match")
    def test_rejects_pdf_without_pdf_signature(self, mock_analyze):
        response = self.client.post(
            "/analyze",
            files={"resume": ("resume.pdf", b"not a PDF", "application/pdf")},
            data={"job_description": "Python developer"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("valid PDF", response.json()["detail"])
        mock_analyze.assert_not_called()

    @patch("app.api.routes.analysis.analyze_match")
    def test_requires_job_description(self, mock_analyze):
        response = self.client.post(
            "/analyze",
            files={"resume": self.resume},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("job description", response.json()["detail"].lower())
        mock_analyze.assert_not_called()

    @patch("app.api.routes.analysis.analyze_match")
    def test_rejects_unsupported_job_description_file(self, mock_analyze):
        response = self.client.post(
            "/analyze",
            files={
                "resume": self.resume,
                "jd_file": ("requirements.docx", b"content", "application/octet-stream"),
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("PDF or TXT", response.json()["detail"])
        mock_analyze.assert_not_called()

    @patch("app.api.routes.analysis.MAX_UPLOAD_BYTES", 4)
    @patch("app.api.routes.analysis.analyze_match")
    def test_rejects_oversized_resume_before_pdf_parsing(self, mock_analyze):
        response = self.client.post(
            "/analyze",
            files={"resume": ("resume.pdf", b"%PDF-1.7", "application/pdf")},
            data={"job_description": "Python developer"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("Resume must be smaller", response.json()["detail"])
        mock_analyze.assert_not_called()

    @patch("app.services.text_extraction.MAX_UPLOAD_BYTES", 4)
    @patch("app.api.routes.analysis.analyze_match")
    def test_rejects_oversized_job_description_file(self, mock_analyze):
        response = self.client.post(
            "/analyze",
            files={
                "resume": self.resume,
                "jd_file": ("job.txt", b"Python developer", "text/plain"),
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("Job description file must be smaller", response.json()["detail"])
        mock_analyze.assert_not_called()

    @patch("app.api.routes.analysis.MAX_JOB_DESCRIPTION_CHARACTERS", 5)
    @patch("app.api.routes.analysis.analyze_match")
    def test_rejects_job_description_text_over_character_limit(self, mock_analyze):
        response = self.client.post(
            "/analyze",
            files={"resume": self.resume},
            data={"job_description": "Python developer"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("characters", response.json()["detail"])
        mock_analyze.assert_not_called()


if __name__ == "__main__":
    unittest.main()
