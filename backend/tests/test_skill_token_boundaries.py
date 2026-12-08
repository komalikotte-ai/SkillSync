import unittest

from app.services.skill_extraction import extract_skills


class SkillTokenBoundaryTests(unittest.TestCase):
    def test_matches_punctuated_language_names(self):
        result = extract_skills("Production code in C++, C# and Node.js")
        self.assertIn("C++", result)
        self.assertIn("C#", result)
        self.assertIn("Node.js", result)

    def test_does_not_match_java_inside_javascript(self):
        result = extract_skills("Frontend development with JavaScript only")
        self.assertIn("JavaScript", result)
        self.assertNotIn("Java", result)

    def test_does_not_match_short_alias_inside_longer_word(self):
        result = extract_skills("The project uses artificial intelligence concepts")
        self.assertNotIn("AI", result)


if __name__ == "__main__":
    unittest.main()
