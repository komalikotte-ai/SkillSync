"""Tests for transparent match-score weighting and edge cases."""

import math
import unittest
from unittest.mock import patch

from app.services.scoring import calculate_match_score


class MatchScoringTests(unittest.TestCase):

    def test_combines_semantic_and_skill_scores_at_documented_weights(self):
        result = calculate_match_score(80.0, 50.0)

        self.assertEqual(result["match_score"], 68.0)
        self.assertEqual(result["semantic_similarity_weight"], 60)
        self.assertEqual(result["skill_match_weight"], 40)

    def test_uses_configured_weight_and_keeps_weights_summing_to_100(self):
        with patch("app.services.scoring.SEMANTIC_SIMILARITY_WEIGHT", 75):
            result = calculate_match_score(80.0, 40.0)
        self.assertEqual(result["match_score"], 70.0)
        self.assertEqual(result["semantic_similarity_weight"], 75)
        self.assertEqual(result["skill_match_weight"], 25)

    def test_uses_semantic_score_when_no_required_skills_are_detected(self):
        result = calculate_match_score(73.26, None)

        self.assertEqual(result["match_score"], 73.3)
        self.assertEqual(result["semantic_similarity_weight"], 100)
        self.assertEqual(result["skill_match_weight"], 0)

    def test_handles_zero_and_full_skill_coverage(self):
        zero = calculate_match_score(100.0, 0.0)
        full = calculate_match_score(0.0, 100.0)

        self.assertEqual(zero["match_score"], 60.0)
        self.assertEqual(full["match_score"], 40.0)

    def test_accepts_score_boundaries(self):
        self.assertEqual(calculate_match_score(0.0, 0.0)["match_score"], 0.0)
        self.assertEqual(calculate_match_score(100.0, 100.0)["match_score"], 100.0)

    def test_rejects_non_finite_semantic_score(self):
        for value in (math.nan, math.inf, -math.inf):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    calculate_match_score(value, 50.0)

    def test_rejects_out_of_range_scores(self):
        with self.assertRaises(ValueError):
            calculate_match_score(-0.1, 50.0)
        with self.assertRaises(ValueError):
            calculate_match_score(50.0, 100.1)

    def test_rejects_non_finite_skill_coverage(self):
        with self.assertRaises(ValueError):
            calculate_match_score(50.0, math.nan)


if __name__ == "__main__":
    unittest.main()
