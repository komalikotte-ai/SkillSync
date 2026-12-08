import test from "node:test";
import assert from "node:assert/strict";

import { normalizeApiBaseUrl } from "./api.js";

test("uses the local backend URL when no value is configured", () => {
  assert.equal(
    normalizeApiBaseUrl(undefined),
    "http://127.0.0.1:8000"
  );
});

test("trims whitespace and trailing slashes", () => {
  assert.equal(
    normalizeApiBaseUrl(" https://api.example.com/v1/// "),
    "https://api.example.com/v1"
  );
});

test("preserves a configured API path", () => {
  assert.equal(
    normalizeApiBaseUrl("https://api.example.com/skillsync"),
    "https://api.example.com/skillsync"
  );
});

test("rejects relative URLs", () => {
  assert.throws(
    () => normalizeApiBaseUrl("/api"),
    /absolute HTTP\(S\) URL/
  );
});

test("rejects non-HTTP protocols", () => {
  assert.throws(
    () => normalizeApiBaseUrl("javascript:alert(1)"),
    /must use HTTP or HTTPS/
  );
});


test("rejects URLs containing embedded usernames or passwords", () => {
  assert.throws(
    () => normalizeApiBaseUrl("https://user:secret@api.example.com"),
    /must not contain embedded credentials/
  );
});
