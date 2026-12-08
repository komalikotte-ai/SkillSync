"""Tests for bounded numeric fields in analysis response schemas."""

import unittest
from pydantic import ValidationError
from app.schemas.analysis_response import ScoreBreakdown


class ScoreBreakdownSchemaTests(unittest.TestCase):
    def test_accepts_valid_score_boundaries(self):
        result = ScoreBreakdown(
            semantic_similarity_weight=0,
            skill_match_weight=100,
            semantic_similarity_score=100,
            skill_match_percentage=0,
        )
        self.assertEqual(result.semantic_similarity_score, 100)

    def test_rejects_scores_above_one_hundred(self):
        with self.assertRaises(ValidationError):
            ScoreBreakdown(
                semantic_similarity_weight=60,
                skill_match_weight=40,
                semantic_similarity_score=101,
                skill_match_percentage=50,
            )

    def test_rejects_negative_weights(self):
        with self.assertRaises(ValidationError):
            ScoreBreakdown(
                semantic_similarity_weight=-1,
                skill_match_weight=101,
                semantic_similarity_score=50,
                skill_match_percentage=50,
            )

    def test_rejects_weights_that_do_not_add_up_to_one_hundred(self):
        with self.assertRaises(ValidationError):
            ScoreBreakdown(semantic_similarity_weight=60, skill_match_weight=30, semantic_similarity_score=75, skill_match_percentage=50)

    def test_allows_unavailable_skill_coverage(self):
        result = ScoreBreakdown(
            semantic_similarity_weight=100,
            skill_match_weight=0,
            semantic_similarity_score=75,
            skill_match_percentage=None,
        )
        self.assertIsNone(result.skill_match_percentage)


if __name__ == "__main__":
    unittest.main()
