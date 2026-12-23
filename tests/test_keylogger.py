"""Tests for the keyboard capture side using a fake keyboard backend."""

import threading
import time

import pytest

import keylogger
import server


class FakeKeyboard:
    """Minimal stand-in for the ``keyboard`` package."""

    def __init__(self):
        self.handler = None
        self.unhooked = False

    def on_press(self, callback, suppress=False):
        self.handler = callback

    def unhook_all(self):
        self.unhooked = True


class FakeEvent:
    def __init__(self, name):
        self.name = name


@pytest.fixture(autouse=True)
def reset_keylogger():
    keylogger._STOP.clear()
    while not keylogger._EVENTS.empty():
        keylogger._EVENTS.get_nowait()
    keylogger._keyboard = None
    yield
    keylogger.stop()


def start_event_server(port, log_path):
    stopping = threading.Event()
    ready = threading.Event()
    thread = threading.Thread(
        target=server.serve,
        args=(ready,),
        kwargs={
            "port": port,
            "log_path": str(log_path),
            "stop_event": stopping,
        },
        daemon=True,
    )
    thread.start()
    assert ready.wait(timeout=5)
    return stopping, thread


def test_hook_enqueues_events():
    fake = FakeKeyboard()
    keylogger._keyboard = fake
    keylogger._install_hook()
    assert fake.handler is not None

    fake.handler(FakeEvent("a"))
    key, timestamp = keylogger._EVENTS.get(timeout=1)
    assert key == "a"
    assert timestamp  # non-empty ISO timestamp


def test_stop_key_sets_stop_flag():
    fake = FakeKeyboard()
    keylogger._keyboard = fake
    keylogger._install_hook()

    fake.handler(FakeEvent("esc"))
    assert keylogger._STOP.is_set()

    # A regular key must not stop the capture.
    keylogger._STOP.clear()
    fake.handler(FakeEvent("a"))
    assert not keylogger._STOP.is_set()


def test_stop_unhooks_keyboard():
    fake = FakeKeyboard()
    keylogger._keyboard = fake
    keylogger._install_hook()
    keylogger.stop()
    assert fake.unhooked


def test_sender_forwards_events_to_event_server(tmp_path, free_port):
    log_path = tmp_path / "events.jsonl"
    stopping, thread = start_event_server(free_port, log_path)
    try:
        sender = threading.Thread(
            target=keylogger._sender_loop,
            args=("127.0.0.1", free_port),
            name="test-sender",
            daemon=True,
        )
        sender.start()

        keylogger._EVENTS.put(("hello", "2026-09-17T00:00:00+03:00"))
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if log_path.exists() and '"key": "hello"' in log_path.read_text(
                encoding="utf-8"
            ):
                break
            time.sleep(0.05)

        assert '"key": "hello"' in log_path.read_text(encoding="utf-8")
    finally:
        keylogger.stop()
        stopping.set()
        thread.join(timeout=5)
