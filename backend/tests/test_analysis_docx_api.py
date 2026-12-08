"""Integration tests for the resume analysis API."""

import unittest
from io import BytesIO
from unittest.mock import patch

from docx import Document
from fastapi.testclient import TestClient

from main import app


def create_docx():
    document = Document()
    document.add_paragraph("Python Developer")
    document.add_paragraph("Experience with FastAPI and SQL")

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


class DOCXAnalysisAPITests(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    @patch("app.api.routes.analysis.analyze_match")
    def test_analyzes_docx_resume(self, mock_analyze):
        mock_analyze.return_value = {
            "match_score": 85.0,
            "semantic_similarity_score": 0.82,
            "skill_match_percentage": 90.0,
            "score_breakdown": {
                "semantic_similarity_weight": 60,
                "skill_match_weight": 40,
                "semantic_similarity_score": 0.82,
                "skill_match_percentage": 90.0,
            },
            "matched_skills": ["Python", "FastAPI"],
            "missing_skills": ["Docker"],
            "resume_skills": ["Python", "FastAPI"],
            "required_skills": ["Python", "FastAPI", "Docker"],
            "suggestions": ["Learn Docker basics"],
        }

        response = self.client.post(
            "/analyze",
            files={
                "resume": (
                    "resume.docx",
                    create_docx(),
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
            data={
                "job_description": "Python developer with FastAPI experience"
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["filename"], "resume.docx")
        self.assertEqual(response.json()["job_description_source"], "text")
        self.assertGreater(response.json()["resume_characters_analyzed"], 0)

        mock_analyze.assert_called_once()

    @patch("app.api.routes.analysis.analyze_match")
    def test_rejects_invalid_docx_upload(self, mock_analyze):
        response = self.client.post(
            "/analyze",
            files={
                "resume": (
                    "resume.docx",
                    b"not a valid DOCX file",
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
            data={
                "job_description": "Python developer"
            },
        )

        self.assertEqual(response.status_code, 400)
        mock_analyze.assert_not_called()


if __name__ == "__main__":
    unittest.main()
