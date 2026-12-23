"""Local HTTP dashboard server.

Serves the captured events (``GET /log``) and a small browser dashboard
(``GET /``) over plain HTTP. This keeps open-in-browser visualization
completely separate from the raw event channel.
"""

import http.server
import logging
import os
import socketserver
import threading

import config

log = logging.getLogger(__name__)

_STOP = threading.Event()

INDEX_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")


def stop() -> None:
    """Signal the serving loop to stop at its next opportunity."""
    _STOP.set()


class _ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


class _Handler(http.server.BaseHTTPRequestHandler):
    server_version = "EduKeyloggerHTTP/1.0"
    log_path = config.LOG_FILE
    index_path = INDEX_PATH

    def do_GET(self) -> None:
        route = self.path.split("?", 1)[0]
        if route in ("/", "/index.html"):
            self._serve_file(self.index_path, "text/html; charset=utf-8")
        elif route == "/log":
            self._serve_file(self.log_path, "application/x-ndjson; charset=utf-8")
        else:
            self.send_error(404, "Not found")

    def _serve_file(self, path: str, content_type: str) -> None:
        try:
            with open(path, "rb") as handle:
                body = handle.read()
        except FileNotFoundError:
            body = b""
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args: object) -> None:
        log.debug(fmt, *args)


def serve(
    ready: threading.Event | None = None,
    host: str = config.HOST,
    port: int = config.HTTP_PORT,
    log_path: str | None = None,
    index_path: str | None = None,
    stop_event: threading.Event | None = None,
) -> None:
    """Run the HTTP dashboard until ``stop()`` is called (or stop_event is set)."""
    stop_flag = stop_event if stop_event is not None else _STOP
    path = log_path or config.LOG_FILE
    html_path = index_path or INDEX_PATH

    class _ConfiguredHandler(_Handler):
        log_path = path
        index_path = html_path

    try:
        httpd = _ThreadingHTTPServer((host, port), _ConfiguredHandler)
    except OSError as err:
        log.error("Cannot bind HTTP server on %s:%s: %s", host, port, err)
        if ready is not None:
            ready.set()
        return
    httpd.timeout = 0.5
    log.info("Dashboard available at http://%s:%s/", host, port)
    if ready is not None:
        ready.set()

    try:
        while not stop_flag.is_set():
            httpd.handle_request()
    finally:
        httpd.server_close()
