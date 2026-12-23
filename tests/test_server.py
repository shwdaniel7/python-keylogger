"""Integration tests for the raw TCP event receiver."""

import socket
import threading
import time

import server
from protocol import event_to_bytes


def wait_for(path, needle, timeout=5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if path.exists() and needle in path.read_text(encoding="utf-8"):
            return True
        time.sleep(0.05)
    return False


def send_raw(port, payload):
    with socket.create_connection(("127.0.0.1", port), timeout=3) as conn:
        conn.sendall(payload)


def test_server_persists_events(tmp_path, free_port):
    stop_event = threading.Event()
    ready = threading.Event()
    log_path = tmp_path / "events.jsonl"

    thread = threading.Thread(
        target=server.serve,
        args=(ready,),
        kwargs={
            "port": free_port,
            "log_path": str(log_path),
            "stop_event": stop_event,
        },
        daemon=True,
    )
    thread.start()
    assert ready.wait(timeout=5), "event server did not start in time"

    try:
        send_raw(
            free_port,
            event_to_bytes("a", "2026-09-17T12:00:00-03:00"),
        )
        assert wait_for(log_path, '"key": "a"')
        assert '"timestamp": "2026-09-17T12:00:00-03:00"' in log_path.read_text(
            encoding="utf-8"
        )
    finally:
        stop_event.set()
        thread.join(timeout=5)


def test_server_handles_multiple_events_in_one_connection(tmp_path, free_port):
    stop_event = threading.Event()
    ready = threading.Event()
    log_path = tmp_path / "events.jsonl"

    thread = threading.Thread(
        target=server.serve,
        args=(ready,),
        kwargs={
            "port": free_port,
            "log_path": str(log_path),
            "stop_event": stop_event,
        },
        daemon=True,
    )
    thread.start()
    assert ready.wait(timeout=5)

    try:
        payload = b"".join(
            [
                event_to_bytes("a", "t1"),
                event_to_bytes("b", "t2"),
                event_to_bytes("c", "t3"),
            ]
        )
        send_raw(free_port, payload)
        assert wait_for(log_path, '"key": "c"')
        text = log_path.read_text(encoding="utf-8")
        assert ("t1" in text) and ("t2" in text) and ("t3" in text)
    finally:
        stop_event.set()
        thread.join(timeout=5)


def test_server_ignores_malformed_lines_without_crashing(tmp_path, free_port):
    stop_event = threading.Event()
    ready = threading.Event()
    log_path = tmp_path / "events.jsonl"

    thread = threading.Thread(
        target=server.serve,
        args=(ready,),
        kwargs={
            "port": free_port,
            "log_path": str(log_path),
            "stop_event": stop_event,
        },
        daemon=True,
    )
    thread.start()
    assert ready.wait(timeout=5)

    try:
        send_raw(free_port, b"garbage that is not json\n" + event_to_bytes("ok", "t"))
        assert wait_for(log_path, '"key": "ok"')
        text = log_path.read_text(encoding="utf-8")
        assert "garbage" not in text  # the malformed line was dropped
    finally:
        stop_event.set()
        thread.join(timeout=5)
