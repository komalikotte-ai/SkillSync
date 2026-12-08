"""Tests for the bounded analysis cache and matching integration."""

import unittest
from unittest.mock import patch

from app.services.analysis_cache import AnalysisCache
from app.services import matching_service


class AnalysisCacheTests(unittest.TestCase):

    def test_returns_a_copy_of_cached_values(self):
        cache = AnalysisCache(ttl_seconds=30, max_entries=2)
        original = {"skills": ["Python"]}
        cache.set("resume-a", original)

        original["skills"].append("Injected")
        cached = cache.get("resume-a")
        cached["skills"].append("Changed")

        self.assertEqual(cache.get("resume-a"), {"skills": ["Python"]})

    def test_expired_entries_are_misses(self):
        cache = AnalysisCache(ttl_seconds=5, max_entries=2)
        with patch("app.services.analysis_cache.monotonic", side_effect=[10, 16]):
            cache.set("resume-a", {"score": 90})
            self.assertIsNone(cache.get("resume-a"))

    def test_evicts_least_recently_used_entry(self):
        cache = AnalysisCache(ttl_seconds=30, max_entries=2)
        cache.set("first", 1)
        cache.set("second", 2)
        self.assertEqual(cache.get("first"), 1)
        cache.set("third", 3)

        self.assertIsNone(cache.get("second"))
        self.assertEqual(cache.get("first"), 1)
        self.assertEqual(cache.get("third"), 3)

    def test_tracks_hits_misses_and_evictions(self):
        cache = AnalysisCache(ttl_seconds=30, max_entries=1)
        self.assertIsNone(cache.get("missing"))
        cache.set("first", {"score": 80})
        self.assertEqual(cache.get("first"), {"score": 80})
        cache.set("second", {"score": 90})
        self.assertEqual(cache.stats, {"hits": 1, "misses": 1, "evictions": 1, "entries": 1})

    def test_clear_removes_entries_without_resetting_activity_counters(self):
        cache = AnalysisCache(ttl_seconds=30, max_entries=2)
        cache.set("first", 1)
        cache.get("first")
        cache.clear()
        self.assertEqual(cache.stats["entries"], 0)
        self.assertEqual(cache.stats["hits"], 1)

    def test_zero_ttl_disables_cache(self):
        cache = AnalysisCache(ttl_seconds=0, max_entries=2)
        cache.set("resume-a", {"score": 90})

        self.assertIsNone(cache.get("resume-a"))


class MatchingServiceCacheTests(unittest.TestCase):

    def setUp(self):
        matching_service.analysis_cache.clear()

    def tearDown(self):
        matching_service.analysis_cache.clear()

    @patch("app.services.matching_service.extract_skills")
    @patch("app.services.matching_service.calculate_semantic_similarity")
    def test_reuses_result_for_identical_inputs(
        self,
        mock_similarity,
        mock_extract_skills,
    ):
        model = object()
        mock_similarity.return_value = 80.0
        mock_extract_skills.side_effect = [
            ["Python", "FastAPI"],
            ["Python", "FastAPI", "Docker"],
        ]

        first = matching_service.analyze_match(
            model, "resume text", "job description"
        )
        second = matching_service.analyze_match(
            model, "resume text", "job description"
        )

        self.assertEqual(first, second)
        mock_similarity.assert_called_once()
        self.assertEqual(mock_extract_skills.call_count, 2)

    @patch("app.services.matching_service.extract_skills", return_value=["Python"])
    @patch("app.services.matching_service.calculate_semantic_similarity", return_value=75.0)
    def test_different_inputs_do_not_share_cached_results(
        self,
        mock_similarity,
        _mock_extract_skills,
    ):
        model = object()
        matching_service.analyze_match(model, "resume one", "job description")
        matching_service.analyze_match(model, "resume two", "job description")

        self.assertEqual(mock_similarity.call_count, 2)


if __name__ == "__main__":
    unittest.main()
