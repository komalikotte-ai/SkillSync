"""Transparent overall match-score calculation."""

import math


def calculate_match_score(
    semantic_similarity_score: float,
    skill_match_percentage: float | None,
) -> dict[str, float | int | None]:
    """Combine semantic similarity and skill coverage using documented weights.

    If no required skills are detected, skill coverage is unavailable and the
    overall score falls back to semantic similarity rather than treating the
    missing skill signal as zero.
    """
    if not math.isfinite(semantic_similarity_score):
        raise ValueError("semantic similarity score must be finite")
    if not 0 <= semantic_similarity_score <= 100:
        raise ValueError("semantic similarity score must be between 0 and 100")

    if skill_match_percentage is None:
        return {
            "match_score": round(semantic_similarity_score, 1),
            "semantic_similarity_weight": 100,
            "skill_match_weight": 0,
        }

    if not math.isfinite(skill_match_percentage):
        raise ValueError("skill match percentage must be finite")
    if not 0 <= skill_match_percentage <= 100:
        raise ValueError("skill match percentage must be between 0 and 100")

    return {
        "match_score": round(
            0.6 * semantic_similarity_score
            + 0.4 * skill_match_percentage,
            1,
        ),
        "semantic_similarity_weight": 60,
        "skill_match_weight": 40,
    }
