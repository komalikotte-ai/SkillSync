"""Tests for work experience extraction."""

import unittest

from app.services.experience_extraction import extract_work_experience


class WorkExperienceExtractionTests(unittest.TestCase):

    def test_extracts_job_title_and_company(self):
        resume = """
        WORK EXPERIENCE
        Python Developer Intern | ABC Technologies
        Jan 2024 - Mar 2024
        • Developed backend APIs
        """

        result = extract_work_experience(resume)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["job_title"], "Python Developer Intern")
        self.assertEqual(result[0]["company"], "ABC Technologies")

    def test_extracts_date_range(self):
        resume = """
        EXPERIENCE
        Software Engineer | Example Company
        Jan 2023 - Dec 2024
        • Built web applications
        """

        result = extract_work_experience(resume)

        self.assertEqual(result[0]["start_date"], "Jan 2023")
        self.assertEqual(result[0]["end_date"], "Dec 2024")
        self.assertFalse(result[0]["is_current"])

    def test_detects_current_employment(self):
        resume = """
        PROFESSIONAL EXPERIENCE
        Developer Intern | Tech Company
        June 2025 - Present
        • Worked on Python projects
        """

        result = extract_work_experience(resume)

        self.assertEqual(len(result), 1)
        self.assertTrue(result[0]["is_current"])

    def test_extracts_responsibilities(self):
        resume = """
        WORK EXPERIENCE
        Data Analyst | Data Company
        2024 - 2025
        • Analyzed business data
        • Created reports
        """

        result = extract_work_experience(resume)

        self.assertEqual(
            result[0]["responsibilities"],
            [
                "Analyzed business data",
                "Created reports",
            ],
        )

    def test_extracts_multiple_experiences(self):
        resume = """
        EXPERIENCE
        Python Developer | Company A
        Jan 2024 - Mar 2024
        • Developed APIs

        Java Developer | Company B
        Apr 2024 - Present
        • Developed applications

        EDUCATION
        Bachelor of Technology
        """

        result = extract_work_experience(resume)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["company"], "Company A")
        self.assertEqual(result[1]["company"], "Company B")

    def test_stops_at_education_section(self):
        resume = """
        EXPERIENCE
        Developer | Company A
        2024 - 2025
        • Built applications

        EDUCATION
        Student
        Jan 2020 - Jan 2024
        """

        result = extract_work_experience(resume)

        self.assertEqual(len(result), 1)

    def test_returns_empty_when_experience_section_missing(self):
        resume = """
        EDUCATION
        Bachelor of Technology
        2022 - 2026
        """

        self.assertEqual(extract_work_experience(resume), [])

    def test_returns_empty_for_invalid_input(self):
        self.assertEqual(extract_work_experience(""), [])
        self.assertEqual(extract_work_experience(None), [])
        self.assertEqual(extract_work_experience(123), [])

    def test_handles_date_only_years(self):
        resume = """
        WORK EXPERIENCE
        Software Intern | Example Ltd
        2023 - 2024
        • Assisted development team
        """

        result = extract_work_experience(resume)

        self.assertEqual(result[0]["start_date"], "2023")
        self.assertEqual(result[0]["end_date"], "2024")

    def test_handles_numeric_month_dates(self):
        resume = """
        EXPERIENCE
        Web Developer | Example Ltd
        01/2024 - 06/2024
        • Created web pages
        """

        result = extract_work_experience(resume)

        self.assertEqual(result[0]["start_date"], "01/2024")
        self.assertEqual(result[0]["end_date"], "06/2024")


if __name__ == "__main__":
    unittest.main()