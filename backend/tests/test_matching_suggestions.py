"""Tests for grouped skill-gap suggestions."""

import unittest
from app.services.matching_service import generate_suggestions


class GroupedSkillGapSuggestionTests(unittest.TestCase):
    def test_adds_category_level_priorities_for_missing_skills(self):
        suggestions = generate_suggestions(
            resume_text="Experienced developer with projects",
            resume_skills=["Python"],
            required_skills=["Python", "Docker", "AWS"],
            missing_skills=["Docker", "AWS"],
            categorized_missing_skills={
                "cloud_devops": ["Docker", "AWS"],
                "databases": [],
            },
        )
        grouped = next(item for item in suggestions if item.startswith("Prioritize these skill groups:"))
        self.assertIn("Cloud Devops: Docker, AWS", grouped)

    def test_keeps_existing_callers_compatible_without_category_data(self):
        suggestions = generate_suggestions(
            resume_text="A short resume",
            resume_skills=["Python"],
            required_skills=["Python"],
            missing_skills=[],
        )
        self.assertTrue(suggestions)
        self.assertFalse(any(item.startswith("Prioritize these skill groups:") for item in suggestions))


if __name__ == "__main__":
    unittest.main()
