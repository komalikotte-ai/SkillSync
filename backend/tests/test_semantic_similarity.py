import unittest
from unittest.mock import patch

import numpy as np
from fastapi import HTTPException

from app.services.matching_service import calculate_semantic_similarity


class FakeModel:
    def __init__(self, embeddings):
        self.embeddings = np.asarray(embeddings, dtype=float)

    def encode(self, texts, normalize_embeddings=True):
        return self.embeddings


class SemanticSimilarityTests(unittest.TestCase):
    def test_returns_percentage_for_identical_embeddings(self):
        model = FakeModel([[1, 0], [1, 0]])
        self.assertEqual(calculate_semantic_similarity(model, "resume", "job"), 100.0)

    def test_clamps_negative_similarity_to_zero(self):
        model = FakeModel([[1, 0], [-1, 0]])
        self.assertEqual(calculate_semantic_similarity(model, "resume", "job"), 0)

    def test_rounds_similarity_to_one_decimal_place(self):
        model = FakeModel([[1, 0], [0.87654, 0.4814]])
        self.assertEqual(calculate_semantic_similarity(model, "resume", "job"), 87.7)

    def test_translates_model_errors_to_safe_http_error(self):
        class BrokenModel:
            def encode(self, *args, **kwargs):
                raise RuntimeError("internal model details")

        with self.assertRaises(HTTPException) as context:
            calculate_semantic_similarity(BrokenModel(), "resume", "job")
        self.assertEqual(context.exception.status_code, 500)
        self.assertNotIn("internal model details", context.exception.detail)


if __name__ == "__main__":
    unittest.main()
