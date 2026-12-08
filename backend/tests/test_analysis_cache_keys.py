"""Regression tests for analysis cache-key input isolation."""

import unittest
from app.services.analysis_cache import build_analysis_cache_key


class CacheKeyIsolationTests(unittest.TestCase):
    def test_identical_inputs_and_same_model_have_stable_key(self):
        model = object()
        self.assertEqual(build_analysis_cache_key(model, "resume", "job"), build_analysis_cache_key(model, "resume", "job"))

    def test_different_resume_text_produces_different_key(self):
        model = object()
        self.assertNotEqual(build_analysis_cache_key(model, "resume A", "job"), build_analysis_cache_key(model, "resume B", "job"))

    def test_different_job_description_produces_different_key(self):
        model = object()
        self.assertNotEqual(build_analysis_cache_key(model, "resume", "job A"), build_analysis_cache_key(model, "resume", "job B"))

    def test_different_model_instances_do_not_share_cached_results(self):
        first_model = object()
        second_model = object()
        self.assertNotEqual(
            build_analysis_cache_key(first_model, "resume", "job"),
            build_analysis_cache_key(second_model, "resume", "job"),
        )

    def test_key_does_not_contain_uploaded_source_text(self):
        key = build_analysis_cache_key(object(), "private resume text", "private job text")
        self.assertNotIn("private", key)
        self.assertEqual(len(key), 64)

    def test_input_boundaries_are_unambiguous(self):
        model = object()
        self.assertNotEqual(build_analysis_cache_key(model, "ab", "c"), build_analysis_cache_key(model, "a", "bc"))


if __name__ == "__main__":
    unittest.main()
