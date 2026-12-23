"""Integration tests for the local HTTP dashboard server."""

import threading
import urllib.error
import urllib.request

import http_server


def get(url):
    return urllib.request.urlopen(url, timeout=3)


def test_http_serves_dashboard_and_log(tmp_path, free_port):
    log_path = tmp_path / "events.jsonl"
    log_path.write_text(
        '{"key": "a", "timestamp": "2026-09-17T12:00:00-03:00"}\n',
        encoding="utf-8",
    )
    index_path = tmp_path / "index.html"
    index_path.write_text("<h1>dashboard</h1>", encoding="utf-8")

    stop_event = threading.Event()
    ready = threading.Event()
    thread = threading.Thread(
        target=http_server.serve,
        args=(ready,),
        kwargs={
            "port": free_port,
            "log_path": str(log_path),
            "index_path": str(index_path),
            "stop_event": stop_event,
        },
        daemon=True,
    )
    thread.start()
    assert ready.wait(timeout=5), "HTTP server did not start in time"

    try:
        with get(f"http://127.0.0.1:{free_port}/log") as resp:
            assert resp.status == 200
            assert '"key": "a"' in resp.read().decode("utf-8")

        with get(f"http://127.0.0.1:{free_port}/") as resp:
            assert "<h1>dashboard</h1>" in resp.read().decode("utf-8")

        with get(f"http://127.0.0.1:{free_port}/index.html") as resp:
            assert "<h1>dashboard</h1>" in resp.read().decode("utf-8")

        try:
            get(f"http://127.0.0.1:{free_port}/missing")
            raise AssertionError("expected a 404 for an unknown route")
        except urllib.error.HTTPError as err:
            assert err.code == 404
    finally:
        stop_event.set()
        thread.join(timeout=5)


def test_http_serves_empty_log_when_no_file(tmp_path, free_port):
    index_path = tmp_path / "index.html"
    index_path.write_text("<h1>dashboard</h1>", encoding="utf-8")

    stop_event = threading.Event()
    ready = threading.Event()
    thread = threading.Thread(
        target=http_server.serve,
        args=(ready,),
        kwargs={
            "port": free_port,
            "log_path": str(tmp_path / "missing.jsonl"),
            "index_path": str(index_path),
            "stop_event": stop_event,
        },
        daemon=True,
    )
    thread.start()
    assert ready.wait(timeout=5)

    try:
        with get(f"http://127.0.0.1:{free_port}/log") as resp:
            assert resp.read() == b""
    finally:
        stop_event.set()
        thread.join(timeout=5)
