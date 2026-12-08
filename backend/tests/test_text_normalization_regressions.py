import unittest

from app.services.text_extraction import _normalize_extracted_text


class TextNormalizationRegressionTests(unittest.TestCase):
    def test_normalizes_compatibility_characters_and_nonbreaking_spaces(self):
        self.assertEqual(_normalize_extracted_text("ＡＩ\u00a0Engineer"), "AI Engineer")

    def test_removes_invisible_formatting_characters(self):
        self.assertEqual(
            _normalize_extracted_text("Py\u200bthon\u00ad Developer\ufeff"),
            "Python Developer",
        )

    def test_normalizes_line_endings_tabs_and_repeated_blank_lines(self):
        self.assertEqual(
            _normalize_extracted_text(" Python\tJava \r\n\r\n\r\n SQL "),
            "Python Java\n\nSQL",
        )

    def test_removes_null_bytes_without_joining_separate_lines(self):
        self.assertEqual(_normalize_extracted_text("First\x00\nSecond"), "First\nSecond")


if __name__ == "__main__":
    unittest.main()
