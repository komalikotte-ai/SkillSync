import unittest

from app.services.skill_extraction import (
    extract_skills,
    extract_categorized_skills,
)


class SkillExtractionTests(unittest.TestCase):

    def test_extracts_programming_languages(self):
        result = extract_skills(
            "Developed applications using Python, Java and JavaScript."
        )

        self.assertIn("Python", result)
        self.assertIn("Java", result)
        self.assertIn("JavaScript", result)

    def test_extracts_soft_skills(self):
        result = extract_categorized_skills(
            "Strong communication, teamwork and leadership skills."
        )

        self.assertIn(
            "Communication",
            result["soft_skills"]
        )
        self.assertIn(
            "Teamwork",
            result["soft_skills"]
        )
        self.assertIn(
            "Leadership",
            result["soft_skills"]
        )

    def test_extracts_multiple_categories(self):
        result = extract_categorized_skills(
            "Python, React, PostgreSQL, Docker and problem solving."
        )

        self.assertIn("Python", result["programming_languages"])
        self.assertIn("React", result["web_development"])
        self.assertIn("PostgreSQL", result["databases"])
        self.assertIn("Docker", result["cloud_devops"])
        self.assertIn("Problem Solving", result["soft_skills"])

    def test_normalizes_aliases(self):
        result = extract_skills(
            "Experienced in JS, TS, ML and AI."
        )

        self.assertIn("JavaScript", result)
        self.assertIn("TypeScript", result)
        self.assertIn("Machine Learning", result)
        self.assertIn("Artificial Intelligence", result)

    def test_aliases_are_added_to_their_categories(self):
        result = extract_categorized_skills(
            "JS, TS, ML, AI, OOP, PowerBI, Postgres and NodeJS"
        )

        self.assertIn("JavaScript", result["programming_languages"])
        self.assertIn("TypeScript", result["programming_languages"])
        self.assertIn("Machine Learning", result["data_science_ai"])
        self.assertIn("Artificial Intelligence", result["data_science_ai"])
        self.assertIn(
            "Object-Oriented Programming",
            result["core_concepts"],
        )
        self.assertIn("Power BI", result["tools_analytics"])
        self.assertIn("PostgreSQL", result["databases"])
        self.assertIn("Node.js", result["web_development"])

    def test_recognizes_common_framework_and_language_spelling_variants(self):
        result = extract_skills(
            "Built apps with Node JS, ReactJS, C Sharp, C Plus Plus and MS SQL."
        )
        self.assertIn("Node.js", result)
        self.assertIn("React", result)
        self.assertIn("C#", result)
        self.assertIn("C++", result)
        self.assertIn("SQL", result)

    def test_recognizes_additional_current_technology_skills(self):
        result = extract_categorized_skills(
            "Next.js, Spring Boot, Generative AI, RAG, DynamoDB, "
            "Terraform, GitHub Actions, Jupyter and Databricks"
        )
        self.assertIn("Next.js", result["web_development"])
        self.assertIn("Spring Boot", result["web_development"])
        self.assertIn("Generative AI", result["data_science_ai"])
        self.assertIn("Retrieval-Augmented Generation", result["data_science_ai"])
        self.assertIn("DynamoDB", result["databases"])
        self.assertIn("Terraform", result["cloud_devops"])
        self.assertIn("GitHub Actions", result["cloud_devops"])
        self.assertIn("Jupyter", result["tools_analytics"])
        self.assertIn("Databricks", result["tools_analytics"])

    def test_maps_sql_server_aliases_to_specific_canonical_skill(self):
        result = extract_skills("MS SQL and Microsoft SQL Server")
        self.assertIn("SQL Server", result)

    def test_extracts_common_data_engineering_and_mobile_skills(self):
        result = extract_categorized_skills(
            "Kafka, Airflow, Snowflake, dbt, ETL, Data Warehousing, "
            "React Native, Flutter, Android, iOS, SwiftUI and Jetpack Compose"
        )
        self.assertEqual(
            result["data_engineering"],
            ["Apache Kafka", "Apache Airflow", "Snowflake", "dbt", "ETL", "Data Warehousing"],
        )
        self.assertEqual(
            result["mobile_development"],
            ["React Native", "Flutter", "Android", "iOS", "SwiftUI", "Jetpack Compose"],
        )

    def test_alias_extraction_does_not_leak_between_calls(self):
        extract_categorized_skills("JS and ML")
        result = extract_categorized_skills("Python")

        self.assertEqual(
            result["programming_languages"],
            ["Python"],
        )
        self.assertEqual(result["data_science_ai"], [])

    def test_case_insensitive_matching(self):
        result = extract_skills("python, REACT and docker")

        self.assertIn("Python", result)
        self.assertIn("React", result)
        self.assertIn("Docker", result)

    def test_avoids_duplicate_skills(self):
        result = extract_skills(
            "Python Python PYTHON and JavaScript JS"
        )

        self.assertEqual(result.count("Python"), 1)
        self.assertEqual(result.count("JavaScript"), 1)

    def test_does_not_match_partial_words(self):
        result = extract_skills(
            "I enjoy problem-solving and working with JavaScript frameworks."
        )

        self.assertNotIn("Java", result)

    def test_handles_empty_input(self):
        self.assertEqual(extract_skills(""), [])
        self.assertEqual(extract_skills("   "), [])

    def test_handles_invalid_input(self):
        self.assertEqual(extract_skills(None), [])

    def test_returns_all_categories_for_empty_text(self):
        result = extract_categorized_skills("")

        self.assertIn("programming_languages", result)
        self.assertIn("soft_skills", result)

        for skills in result.values():
            self.assertEqual(skills, [])


if __name__ == "__main__":
    unittest.main()