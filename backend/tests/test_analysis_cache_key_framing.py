import unittest

from app.services.analysis_cache import build_analysis_cache_key


class FakeModel:
    name_or_path = "test-model"


class AnalysisCacheKeyFramingTests(unittest.TestCase):
    def test_distinguishes_different_resume_and_job_boundaries(self):
        model = FakeModel()
        first = build_analysis_cache_key(model, "ab", "c")
        second = build_analysis_cache_key(model, "a", "bc")
        self.assertNotEqual(first, second)

    def test_distinguishes_empty_resume_from_empty_job_description(self):
        model = FakeModel()
        first = build_analysis_cache_key(model, "", "resume")
        second = build_analysis_cache_key(model, "resume", "")
        self.assertNotEqual(first, second)

    def test_key_is_fixed_length_digest_and_does_not_expose_source_text(self):
        key = build_analysis_cache_key(FakeModel(), "private resume phrase", "target role")
        self.assertEqual(len(key), 64)
        self.assertNotIn("private", key)
        self.assertNotIn("target", key)


if __name__ == "__main__":
    unittest.main()
