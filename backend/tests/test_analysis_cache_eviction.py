import unittest

from app.services.analysis_cache import AnalysisCache


class AnalysisCacheEvictionTests(unittest.TestCase):
    def test_evicts_least_recently_used_entry_when_capacity_is_reached(self):
        cache = AnalysisCache(ttl_seconds=60, max_entries=2)
        cache.set("first", {"value": 1})
        cache.set("second", {"value": 2})
        self.assertEqual(cache.get("first"), {"value": 1})
        cache.set("third", {"value": 3})

        self.assertIsNone(cache.get("second"))
        self.assertEqual(cache.get("first"), {"value": 1})
        self.assertEqual(cache.get("third"), {"value": 3})
        self.assertEqual(cache.stats["evictions"], 1)

    def test_stored_and_returned_values_are_defensive_copies(self):
        cache = AnalysisCache(ttl_seconds=60, max_entries=2)
        original = {"skills": ["Python"]}
        cache.set("analysis", original)
        original["skills"].append("Injected")

        returned = cache.get("analysis")
        self.assertEqual(returned, {"skills": ["Python"]})
        returned["skills"].append("Changed")
        self.assertEqual(cache.get("analysis"), {"skills": ["Python"]})

    def test_clear_removes_entries_without_resetting_activity_counters(self):
        cache = AnalysisCache(ttl_seconds=60, max_entries=2)
        cache.set("one", 1)
        cache.get("missing")
        cache.clear()
        self.assertIsNone(cache.get("one"))
        self.assertEqual(cache.stats["entries"], 0)
        self.assertEqual(cache.stats["misses"], 2)


if __name__ == "__main__":
    unittest.main()
