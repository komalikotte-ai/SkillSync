"""Tests for work experience extraction."""

import unittest

from app.services.experience_extraction import extract_work_experience


class WorkExperienceExtractionTests(unittest.TestCase):
    def test_extracts_job_title_and_company(self):
        result = extract_work_experience(
            "WORK EXPERIENCE\nPython Developer Intern | ABC Technologies\n"
            "Jan 2024 - Mar 2024\n• Developed backend APIs"
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["job_title"], "Python Developer Intern")
        self.assertEqual(result[0]["company_name"], "ABC Technologies")

    def test_extracts_date_range(self):
        result = extract_work_experience(
            "EXPERIENCE\nSoftware Engineer | Example Company\n"
            "Jan 2023 - Dec 2024\n• Built web applications"
        )
        self.assertEqual(result[0]["start_date"], "Jan 2023")
        self.assertEqual(result[0]["end_date"], "Dec 2024")
        self.assertFalse(result[0]["is_current"])

    def test_recognizes_sept_abbreviation_in_date_ranges(self):
        result = extract_work_experience(
            "WORK EXPERIENCE\nDeveloper | Example Co\nSept 2023 - Dec 2023\n"
            "• Built internal tools"
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["start_date"], "Sept 2023")
        self.assertEqual(result[0]["end_date"], "Dec 2023")

    def test_recognizes_dotted_month_abbreviations(self):
        result = extract_work_experience(
            "EXPERIENCE\nDeveloper | Example Co\nJan. 2023 - Sept. 2023\n"
            "• Built internal tools"
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["start_date"], "Jan. 2023")
        self.assertEqual(result[0]["end_date"], "Sept. 2023")

    def test_recognizes_iso_year_month_date_ranges(self):
        result = extract_work_experience(
            "EXPERIENCE\nDeveloper | Example Co\n2024-01 - 2024-06\n"
            "• Built internal tools"
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["start_date"], "2024-01")
        self.assertEqual(result[0]["end_date"], "2024-06")

    def test_detects_current_employment(self):
        result = extract_work_experience(
            "PROFESSIONAL EXPERIENCE\nDeveloper Intern | Tech Company\n"
            "June 2025 - Present\n• Worked on Python projects"
        )
        self.assertTrue(result[0]["is_current"])
        self.assertIsNone(result[0]["end_date"])

    def test_extracts_responsibilities(self):
        result = extract_work_experience(
            "WORK EXPERIENCE\nData Analyst | Data Company\n2024 - 2025\n"
            "• Analyzed business data\n• Created reports"
        )
        self.assertEqual(
            result[0]["description"],
            "Analyzed business data Created reports",
        )

    def test_extracts_multiple_experiences_without_mixing_descriptions(self):
        result = extract_work_experience(
            "EXPERIENCE\nPython Developer | Company A\nJan 2024 - Mar 2024\n"
            "• Developed APIs\nDesigned internal workflows\n"
            "Java Developer | Company B\nApr 2024 - Present\n"
            "• Developed applications\nEDUCATION\nB.Tech"
        )
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["company_name"], "Company A")
        self.assertEqual(result[1]["company_name"], "Company B")
        self.assertEqual(
            result[0]["description"],
            "Developed APIs Designed internal workflows",
        )
        self.assertEqual(
            result[1]["description"],
            "Developed applications",
        )


    def test_extracts_inline_date_range_in_role_heading(self):
        result = extract_work_experience(
            "WORK EXPERIENCE\n"
            "Backend Developer | Acme Systems Jan 2024 - Present\n"
            "• Built REST APIs\n"
            "EDUCATION\nB.Tech"
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["job_title"], "Backend Developer")
        self.assertEqual(result[0]["company_name"], "Acme Systems")
        self.assertEqual(result[0]["start_date"], "Jan 2024")
        self.assertIsNone(result[0]["end_date"])
        self.assertTrue(result[0]["is_current"])
        self.assertEqual(result[0]["description"], "Built REST APIs")

    def test_keeps_consecutive_inline_date_entries_separate(self):
        result = extract_work_experience(
            "EXPERIENCE\n"
            "Python Developer | Company A 2022 - 2023\n"
            "• Built APIs\n"
            "Data Analyst | Company B 2024 - Present\n"
            "• Created reports"
        )

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["company_name"], "Company A")
        self.assertEqual(result[0]["description"], "Built APIs")
        self.assertEqual(result[1]["company_name"], "Company B")
        self.assertEqual(result[1]["description"], "Created reports")

    def test_extracts_role_and_company_separated_by_at_symbol(self):
        result = extract_work_experience(
            "WORK EXPERIENCE\nBackend Engineer @ Acme Labs 2023 - Present\n"
            "• Designed APIs"
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["job_title"], "Backend Engineer")
        self.assertEqual(result[0]["company_name"], "Acme Labs")
        self.assertTrue(result[0]["is_current"])

    def test_extracts_role_and_company_separated_by_em_dash(self):
        result = extract_work_experience(
            "EXPERIENCE\nData Analyst — Northwind 2022 - 2024\n"
            "• Built dashboards"
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["job_title"], "Data Analyst")
        self.assertEqual(result[0]["company_name"], "Northwind")

    def test_stops_at_profile_and_objective_sections(self):
        result = extract_work_experience(
            "EXPERIENCE\nDeveloper | Company A\n2024 - 2025\n"
            "• Built APIs\nPROFILE\nPython developer\n"
            "Jan 2020 - Dec 2020\n• Career objective text"
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["description"], "Built APIs")

    def test_stops_at_education_section(self):
        result = extract_work_experience(
            "EXPERIENCE\nDeveloper | Company A\n2024 - 2025\n"
            "• Built applications\nEDUCATION\nStudent\n2020 - 2024"
        )
        self.assertEqual(len(result), 1)

    def test_recognizes_career_history_heading(self):
        result = extract_work_experience(
            "CAREER HISTORY\nSoftware Engineer | Example Ltd\n"
            "2023 - 2024\n• Built internal tools\nEDUCATION\nB.Tech"
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["job_title"], "Software Engineer")
        self.assertEqual(result[0]["company_name"], "Example Ltd")

    def test_recognizes_internship_experience_heading(self):
        result = extract_work_experience(
            "INTERNSHIP EXPERIENCE\nAI Intern | Example Labs\n"
            "Jan 2025 - Present\n• Built a prototype"
        )
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0]["is_current"])

    def test_returns_empty_without_experience_section(self):
        self.assertEqual(
            extract_work_experience("EDUCATION\nB.Tech\n2022 - 2026"), []
        )

    def test_returns_empty_for_invalid_input(self):
        self.assertEqual(extract_work_experience(""), [])
        self.assertEqual(extract_work_experience(None), [])
        self.assertEqual(extract_work_experience(123), [])

    def test_handles_year_only_dates(self):
        result = extract_work_experience(
            "WORK EXPERIENCE\nSoftware Intern | Example Ltd\n"
            "2023 - 2024\n• Assisted development team"
        )
        self.assertEqual(result[0]["start_date"], "2023")
        self.assertEqual(result[0]["end_date"], "2024")

    def test_handles_numeric_month_dates(self):
        result = extract_work_experience(
            "EXPERIENCE\nWeb Developer | Example Ltd\n"
            "01/2024 - 06/2024\n• Created web pages"
        )
        self.assertEqual(result[0]["start_date"], "01/2024")
        self.assertEqual(result[0]["end_date"], "06/2024")


if __name__ == "__main__":
    unittest.main()
