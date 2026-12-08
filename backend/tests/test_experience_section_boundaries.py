import unittest

from app.services.experience_extraction import extract_work_experience


class ExperienceSectionBoundaryTests(unittest.TestCase):
    def test_extracts_current_role_and_normalizes_present_end_date(self):
        result = extract_work_experience(
            "Work Experience\nSoftware Engineer | Acme\nJan 2024 - Present\n"
            "- Built APIs\nEducation\nB.Tech 2023"
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["job_title"], "Software Engineer")
        self.assertEqual(result[0]["company_name"], "Acme")
        self.assertIsNone(result[0]["end_date"])
        self.assertTrue(result[0]["is_current"])
        self.assertEqual(result[0]["description"], "Built APIs")

    def test_does_not_consume_education_after_experience_section(self):
        result = extract_work_experience(
            "Experience\nDeveloper at Example Corp\n2021 - 2023\n"
            "- Maintained services\nEducation\nPython coursework"
        )
        self.assertEqual(len(result), 1)
        self.assertNotIn("Python coursework", result[0]["description"] or "")

    def test_returns_empty_for_missing_experience_section(self):
        self.assertEqual(extract_work_experience("Education\nB.Tech\nProjects\nApp"), [])

    def test_returns_empty_for_non_string_input(self):
        self.assertEqual(extract_work_experience(None), [])


if __name__ == "__main__":
    unittest.main()
