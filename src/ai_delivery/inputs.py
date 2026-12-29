"""Bounded local exports shared by the delivery checks."""

import json
import re
from datetime import UTC, datetime


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def reject_constant(_):
    raise ValueError("nonfinite JSON value")


def token(value):
    return (
        isinstance(value, str)
        and value.isprintable()
        and value.strip() == value
        and bool(value)
    )


def instant(value):
    """Compare offset-aware timestamps without silently rounding subsecond boundaries."""
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)",
        value,
        re.ASCII,
    ):
        raise ValueError("expected an ISO timestamp with seconds and UTC offset")
    try:
        return datetime.fromisoformat(value).astimezone(UTC)
    except (ValueError, OverflowError):
        raise ValueError("invalid timestamp") from None


def read_text(path):
    limit = 16 * 1024 * 1024
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("input exceeds 16 MiB")
    return raw.decode("utf-8")


def read_json(path):
    text = read_text(path)
    try:
        return json.loads(
            text, object_pairs_hook=unique_object, parse_constant=reject_constant
        )
    except (ValueError, RecursionError):
        raise ValueError("expected valid JSON with unique keys") from None
