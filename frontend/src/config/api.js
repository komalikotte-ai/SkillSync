/** Frontend API endpoint configuration. */

const DEFAULT_API_URL = "http://127.0.0.1:8000";

/**
 * Normalize and validate a public API base URL.
 * Only HTTP(S) URLs are accepted; trailing slashes are removed so callers
 * can safely append route paths.
 */
export function normalizeApiBaseUrl(value) {
  const candidate =
    typeof value === "string" && value.trim()
      ? value.trim()
      : DEFAULT_API_URL;

  let parsed;
  try {
    parsed = new URL(candidate);
  } catch {
    throw new Error("VITE_API_URL must be an absolute HTTP(S) URL.");
  }

  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    throw new Error("VITE_API_URL must use HTTP or HTTPS.");
  }

  if (parsed.username || parsed.password) {
    throw new Error("VITE_API_URL must not contain embedded credentials.");
  }

  if (parsed.search || parsed.hash) {
    throw new Error("VITE_API_URL must not contain a query string or fragment.");
  }

  return candidate.replace(/\/+$/, "");
}

const configuredApiUrl = import.meta.env?.VITE_API_URL;

export const API_URL = normalizeApiBaseUrl(configuredApiUrl);
