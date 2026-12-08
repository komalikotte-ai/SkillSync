"""Tests for request ID middleware and header handling."""

import re
import unittest

from fastapi.testclient import TestClient
from fastapi import Request

from app.core.application import create_app
from app.core.request_ids import resolve_request_id


class RequestIdHelperTests(unittest.TestCase):

    def test_preserves_safe_request_id(self):
        self.assertEqual(resolve_request_id("trace-123.abc_9"), "trace-123.abc_9")

    def test_generates_id_when_missing(self):
        first = resolve_request_id(None)
        second = resolve_request_id(None)

        self.assertRegex(first, r"^[0-9a-f]{32}$")
        self.assertNotEqual(first, second)

    def test_rejects_unsafe_or_oversized_request_id(self):
        for candidate in ("bad id", "id\\nforged", "x" * 65, "<script>"):
            with self.subTest(candidate=candidate):
                self.assertRegex(resolve_request_id(candidate), r"^[0-9a-f]{32}$")


class RequestIdMiddlewareTests(unittest.TestCase):

    def setUp(self):
        self.app = create_app()

        @self.app.get("/request-id-test")
        async def request_id_test(request: Request):
            return {"request_id": request.state.request_id}

        self.client = TestClient(self.app)

    def test_returns_client_request_id_in_body_and_header(self):
        response = self.client.get(
            "/request-id-test",
            headers={"X-Request-ID": "client-trace-42"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["X-Request-ID"], "client-trace-42")
        self.assertEqual(response.json()["request_id"], "client-trace-42")

    def test_generates_request_id_when_header_is_missing(self):
        response = self.client.get("/request-id-test")

        self.assertEqual(response.status_code, 200)
        self.assertRegex(response.headers["X-Request-ID"], r"^[0-9a-f]{32}$")
        self.assertEqual(
            response.json()["request_id"],
            response.headers["X-Request-ID"],
        )

    def test_replaces_invalid_client_request_id(self):
        response = self.client.get(
            "/request-id-test",
            headers={"X-Request-ID": "invalid request id"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertRegex(response.headers["X-Request-ID"], r"^[0-9a-f]{32}$")


if __name__ == "__main__":
    unittest.main()
