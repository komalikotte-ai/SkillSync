"""Tests for categorized skill insights in matching results."""

import unittest
from unittest.mock import patch

from app.services.matching_service import analyze_match


class CategorizedSkillInsightTests(unittest.TestCase):
    @patch("app.services.matching_service.analysis_cache.get", return_value=None)
    @patch("app.services.matching_service.analysis_cache.set")
    @patch("app.services.matching_service.calculate_semantic_similarity", return_value=80.0)
    @patch("app.services.matching_service.extract_skills", side_effect=[["Python", "React"], ["Python", "Docker"]])
    @patch("app.services.matching_service.extract_categorized_skills", side_effect=[
        {"programming_languages": ["Python"], "web_development": ["React"]},
        {"programming_languages": ["Python"], "cloud_devops": ["Docker"]},
    ])
    def test_returns_categorized_resume_required_matched_and_missing_skills(
        self, _categorized, _flat, _similarity, _cache_set, _cache_get
    ):
        result = analyze_match(object(), "resume", "job")
        self.assertEqual(result["categorized_resume_skills"]["web_development"], ["React"])
        self.assertEqual(result["categorized_required_skills"]["cloud_devops"], ["Docker"])
        self.assertEqual(result["categorized_matched_skills"]["programming_languages"], ["Python"])
        self.assertEqual(result["categorized_missing_skills"]["cloud_devops"], ["Docker"])
        self.assertEqual(result["matched_skills"], ["Python"])
        self.assertEqual(result["missing_skills"], ["Docker"])


if __name__ == "__main__":
    unittest.main()
