import unittest

from app.services.matching_service import generate_suggestions


class SuggestionGenerationTests(unittest.TestCase):
    def test_reports_missing_skills_and_prioritized_categories(self):
        result = generate_suggestions(
            "A sufficiently detailed resume " * 20,
            ["Python"],
            ["Python", "Docker"],
            ["Docker"],
            {"cloud_devops": ["Docker"]},
        )
        self.assertTrue(any("Docker" in item for item in result))
        self.assertTrue(any("Cloud Devops" in item for item in result))

    def test_prompts_for_skills_section_when_resume_has_no_detected_skills(self):
        result = generate_suggestions("Resume content " * 60, [], ["Python"], ["Python"])
        self.assertTrue(any("skills section" in item for item in result))

    def test_explains_when_job_description_has_no_dictionary_skills(self):
        result = generate_suggestions("Resume content " * 60, ["Python"], [], [])
        self.assertTrue(any("No skills from the built-in dictionary" in item for item in result))

    def test_flags_very_short_extractable_resume_text(self):
        result = generate_suggestions("Short resume", ["Python"], ["Python"], [])
        self.assertTrue(any("relatively little extractable text" in item for item in result))

    def test_returns_general_action_when_no_other_condition_applies(self):
        result = generate_suggestions("Resume content " * 60, ["Python"], ["Python"], [])
        self.assertTrue(any("All detected job-description skills" in item for item in result))


if __name__ == "__main__":
    unittest.main()
