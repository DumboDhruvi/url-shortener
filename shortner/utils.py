"""Utility helpers for URL normalization, validation, and short-code generation."""

import re
import secrets
from string import ascii_lowercase, ascii_uppercase, digits

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator

CHARS = ascii_lowercase + ascii_uppercase + digits
ALIAS_PATTERN = re.compile(r"^[A-Za-z0-9_-]{3,32}$")
RESERVED_ALIASES = {"admin", "api", "static"}
_url_validator = URLValidator(schemes=["http", "https"])


def generate_short_code(length: int = 6) -> str:
    """Generate a cryptographically random alphanumeric short code."""
    return "".join(secrets.choice(CHARS) for _ in range(length))


def gen(length: int = 6) -> str:
    """Backward-compatible alias for generate_short_code."""
    return generate_short_code(length)


def normalize_and_validate_url(raw_url: str) -> str:
    """Normalize a user-supplied URL and ensure it is a valid http/https URL."""
    url = (raw_url or "").strip()
    if not url:
        raise ValidationError("Please enter a URL to shorten.")

    # Reject dangerous schemes explicitly before auto-prepending https://
    lowered = url.lower()
    if "://" in url and not lowered.startswith(("http://", "https://")):
        raise ValidationError("Only http:// and https:// URLs are supported.")
    if lowered.startswith(("javascript:", "data:", "vbscript:", "file:")):
        raise ValidationError("Only http:// and https:// URLs are supported.")

    if not lowered.startswith(("http://", "https://")):
        url = "https://" + url

    _url_validator(url)
    return url


def validate_custom_alias(alias: str) -> str:
    """Validate an optional custom short-code alias."""
    cleaned = (alias or "").strip()
    if not cleaned:
        return ""
    if cleaned.lower() in RESERVED_ALIASES:
        raise ValidationError("That alias is reserved. Please choose another.")
    if not ALIAS_PATTERN.match(cleaned):
        raise ValidationError("Custom alias must be 3–32 characters (letters, numbers, '-' or '_').")
    return cleaned
