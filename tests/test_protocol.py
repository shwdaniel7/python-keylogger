"""Unit tests for the JSON-lines wire protocol."""

import pytest

from protocol import bytes_to_event, event_to_bytes


def test_round_trip():
    raw = event_to_bytes("a", "2026-09-17T12:00:00-03:00")
    event = bytes_to_event(raw)
    assert event == {"key": "a", "timestamp": "2026-09-17T12:00:00-03:00"}


def test_payload_is_a_single_line():
    raw = event_to_bytes("enter", "ts")
    assert raw.endswith(b"\n")
    assert b"\n" not in raw[:-1]


def test_unicode_key_round_trip():
    assert bytes_to_event(event_to_bytes("ç", "ts"))["key"] == "ç"


@pytest.mark.parametrize(
    "payload",
    [
        b"",
        b"\n",
        b"not json\n",
        b'{"timestamp": "ts"}\n',
        b'{"key": "a"}\n',
        b"[1, 2]\n",
        b'{"key": "", "timestamp": "ts"}\n',
    ],
)
def test_malformed_payloads_raise(payload):
    with pytest.raises(ValueError):
        bytes_to_event(payload)
