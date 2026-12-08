"""Tests for request duration logging in the HTTP middleware."""

import logging
import unittest
from fastapi.testclient import TestClient
from app.core.application import create_app


class RequestTimingTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()

        @self.app.get("/timing-success")
        async def success():
            return {"ok": True}

        @self.app.get("/timing-failure")
        async def failure():
            raise RuntimeError("expected test failure")

        self.client = TestClient(self.app, raise_server_exceptions=False)

    def test_logs_duration_for_successful_requests(self):
        with self.assertLogs("skillsync.requests", level=logging.INFO) as captured:
            response = self.client.get("/timing-success")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(any("duration_ms=" in message for message in captured.output))

    def test_logs_duration_and_request_id_for_failed_requests(self):
        with self.assertLogs("skillsync.requests", level=logging.ERROR) as captured:
            response = self.client.get("/timing-failure", headers={"X-Request-ID": "timing-test-1"})
        self.assertEqual(response.status_code, 500)
        combined = " ".join(captured.output)
        self.assertIn("timing-test-1", combined)
        self.assertIn("duration_ms=", combined)


if __name__ == "__main__":
    unittest.main()
