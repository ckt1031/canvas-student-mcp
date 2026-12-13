"""URL, path validation, and retry helpers for the Canvas API client."""

import re

import httpx

_API_VERSION_RE = re.compile(r"/api/v\d+$")


def normalize_api_base(api_base: str) -> str:
    """Normalize a Canvas API base URL to end with ``/api/v<N>``.

    Accepts ``https://canvas.ust.hk/api``, ``https://canvas.ust.hk/api/v1``,
    ``https://canvas.ust.hk/lms/api``, or a bare origin like ``https://canvas.ust.hk``.
    """
    cleaned = api_base.strip().rstrip("/")
    if not cleaned:
        raise ValueError("CANVAS_API_BASE must not be empty")

    try:
        parsed = httpx.URL(cleaned)
    except httpx.InvalidURL as exc:
        raise ValueError(f"Invalid CANVAS_API_BASE URL: {api_base!r}") from exc

    if parsed.scheme not in ("http", "https") or not parsed.host:
        raise ValueError(
            f"Invalid CANVAS_API_BASE URL (expected http(s) with host): {api_base!r}"
        )

    if _API_VERSION_RE.search(cleaned):
        return cleaned
    if cleaned.endswith("/api"):
        return f"{cleaned}/v1"
    return f"{cleaned}/api/v1"


def is_same_origin(url: str | httpx.URL, base_url: str | httpx.URL) -> bool:
    """Return whether ``url`` shares scheme, host, and port with ``base_url``."""
    try:
        target = httpx.URL(url)
        base = httpx.URL(base_url)
    except httpx.InvalidURL, TypeError:
        return False

    return (
        target.scheme in ("http", "https")
        and bool(target.host)
        and (target.scheme, target.host, target.port)
        == (base.scheme, base.host, base.port)
    )


def validate_path(path: str) -> str:
    """Validate and normalize a relative Canvas API endpoint path."""
    normalized = path if path.startswith("/") else f"/{path}"
    for delimiter in ("?", "#"):
        if delimiter in normalized:
            raise ValueError(
                f"Invalid endpoint path: {delimiter!r} is not allowed in path"
            )
    if any(segment == ".." for segment in normalized.split("/")):
        raise ValueError("Invalid endpoint path: '..' traversal is not allowed")
    return normalized


def parse_retry_after(
    header: str | None,
    attempt: int,
    initial_backoff: float = 1.0,
    max_wait: float = 60.0,
) -> float:
    """Parse a positive Retry-After header (clamped) or compute exponential backoff."""
    if header:
        try:
            seconds = float(header.strip())
            if seconds > 0:
                return min(seconds, max_wait)
        except ValueError:
            pass
    return min(initial_backoff * (2**attempt), max_wait)


def course_context_code(course_id: int | str) -> str:
    """Format a Canvas course context code such as ``course_12345``."""
    raw = str(course_id)
    return raw if raw.startswith("course_") else f"course_{raw}"


__all__ = [
    "course_context_code",
    "is_same_origin",
    "normalize_api_base",
    "parse_retry_after",
    "validate_path",
]
