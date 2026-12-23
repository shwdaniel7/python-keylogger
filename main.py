"""Entry point.

Wires together the event receiver, the local dashboard server and the
keyboard capture, then blocks until the user presses ESC or Ctrl+C.
"""

import logging
import threading

import config
import http_server
import keylogger
import server

log = logging.getLogger("main")


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    )

    event_ready = threading.Event()
    http_ready = threading.Event()

    event_thread = threading.Thread(
        target=server.serve,
        args=(event_ready,),
        name="event-server",
        daemon=True,
    )
    http_thread = threading.Thread(
        target=http_server.serve,
        args=(http_ready,),
        name="http-server",
        daemon=True,
    )
    event_thread.start()
    http_thread.start()

    event_ready.wait(timeout=5)
    http_ready.wait(timeout=5)

    try:
        keylogger.run(config.HOST, config.EVENT_PORT)
    except KeyboardInterrupt:
        log.info("Interrupted by user (Ctrl+C).")
    finally:
        keylogger.stop()
        server.stop()
        http_server.stop()


if __name__ == "__main__":
    main()
