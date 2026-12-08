import unittest

from app.core.request_ids import resolve_request_id


class RequestIdBoundaryTests(unittest.TestCase):
    def test_accepts_maximum_length_safe_identifier(self):
        candidate = "a" * 64
        self.assertEqual(resolve_request_id(candidate), candidate)

    def test_replaces_identifier_one_character_over_limit(self):
        result = resolve_request_id("a" * 65)
        self.assertRegex(result, r"^[0-9a-f]{32}$")

    def test_replaces_newline_unicode_and_space_identifiers(self):
        for candidate in ("trace\nforged", "café", "trace id"):
            with self.subTest(candidate=candidate):
                self.assertRegex(resolve_request_id(candidate), r"^[0-9a-f]{32}$")

    def test_accepts_safe_punctuation(self):
        candidate = "trace.id_2026-12"
        self.assertEqual(resolve_request_id(candidate), candidate)


if __name__ == "__main__":
    unittest.main()
