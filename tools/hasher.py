"""Utility: deterministic article ID from URL using SHA256."""
import hashlib


def make_id(url: str) -> str:
    """Return first 16 chars of SHA256 hex digest of the URL."""
    return hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
