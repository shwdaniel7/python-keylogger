"""Wire protocol shared by the capture side and the event receiver.

Events travel as JSON Lines: one compact JSON object per line. This gives
us both a natural frame boundary (the newline) and a self-describing
payload that the local dashboard can parse directly.

On the wire every message looks like::

    {"key": "a", "timestamp": "2026-09-17T12:00:00-03:00"}
"""

import json

_EVENT_FIELDS = ("key", "timestamp")


def event_to_bytes(key: str, timestamp: str) -> bytes:
    """Serialize a single key event into wire bytes (one JSON line)."""
    payload = json.dumps(
        {"key": key, "timestamp": timestamp},
        ensure_ascii=False,
    )
    return (payload + "\n").encode("utf-8")


def bytes_to_event(raw: bytes) -> dict[str, str]:
    """Parse one JSON line back into a ``{"key", "timestamp"}`` dict.

    Raises:
        ValueError: if the payload is not a well-formed key event.
    """
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as err:
        raise ValueError(f"invalid JSON event: {err}") from err

    if not isinstance(payload, dict):
        raise ValueError("event payload must be a JSON object")

    missing = [field for field in _EVENT_FIELDS if field not in payload]
    if missing:
        raise ValueError(f"event is missing required field(s): {', '.join(missing)}")

    key = str(payload["key"])
    if not key:
        raise ValueError("event key must not be empty")

    return {"key": key, "timestamp": str(payload["timestamp"])}
