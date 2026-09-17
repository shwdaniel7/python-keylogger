"""Event receiver.

Listens for key events sent by the capture side and persists them to a log
file. Each connection is handled on its own thread so that capturing never
blocks on a slow client.

The event server is intentionally local-only (127.0.0.1) and the log file
lives in the system temporary directory.
"""

import logging
import socket
import threading

import config
from protocol import bytes_to_event

log = logging.getLogger(__name__)

_STOP = threading.Event()
_WRITE_LOCK = threading.Lock()


def stop() -> None:
    """Signal the serving loop to stop at its next opportunity."""
    _STOP.set()


def _append_line(line: bytes, log_path: str) -> None:
    with _WRITE_LOCK:
        with open(log_path, "ab") as handle:
            handle.write(line)
            handle.write(b"\n")


def _process_line(line: bytes, log_path: str) -> None:
    try:
        event = bytes_to_event(line)
    except ValueError as err:
        log.warning("Ignoring malformed event: %s", err)
        return
    log.info("Key %r @ %s", event["key"], event["timestamp"])
    _append_line(line, log_path)


def _handle_connection(connection: socket.socket, log_path: str) -> None:
    with connection:
        pending = b""
        while True:
            chunk = connection.recv(config.BUFFER_SIZE)
            if not chunk:
                break
            pending += chunk
            while b"\n" in pending:
                line, pending = pending.split(b"\n", 1)
                if line.strip():
                    _process_line(line, log_path)


def serve(
    ready: threading.Event | None = None,
    host: str = config.HOST,
    port: int = config.EVENT_PORT,
    log_path: str | None = None,
    stop_event: threading.Event | None = None,
) -> None:
    """Run the event server until ``stop()`` is called (or stop_event is set).

    If the server cannot bind, the ``ready`` event is still set so callers
    do not block forever; the capture side will simply buffer events and
    log warnings until the port becomes available.
    """
    stop_flag = stop_event if stop_event is not None else _STOP
    path = log_path or config.LOG_FILE

    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        listener.bind((host, port))
    except OSError as err:
        log.error("Cannot bind event server on %s:%s: %s", host, port, err)
        if ready is not None:
            ready.set()
        return
    listener.listen(5)
    listener.settimeout(0.5)
    log.info("Event server listening on %s:%s", host, port)
    if ready is not None:
        ready.set()

    try:
        while not stop_flag.is_set():
            try:
                connection, _ = listener.accept()
            except socket.timeout:
                continue
            threading.Thread(
                target=_handle_connection,
                args=(connection, path),
                name="event-client",
                daemon=True,
            ).start()
    finally:
        listener.close()