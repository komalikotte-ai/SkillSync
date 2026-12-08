"""Integration tests for the configured CORS origin policy."""

import unittest
from fastapi.testclient import TestClient
from app.core.application import create_app


class CORSPolicyTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())

    def test_allows_configured_local_frontend_origin_with_credentials(self):
        response = self.client.options(
            "/health",
            headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("access-control-allow-origin"), "http://localhost:5173")
        self.assertEqual(response.headers.get("access-control-allow-credentials"), "true")

    def test_does_not_grant_unknown_origin_access(self):
        response = self.client.get("/health", headers={"Origin": "https://untrusted.example"})
        self.assertNotEqual(response.headers.get("access-control-allow-origin"), "https://untrusted.example")


if __name__ == "__main__":
    unittest.main()
