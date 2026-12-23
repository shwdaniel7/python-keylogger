"""Central configuration for the educational keylogger.

Every setting can be overridden through environment variables, so the
program can be adapted without touching the source code.

Available variables:

- ``KEYLOGGER_HOST``          interface to bind on      (default: 127.0.0.1)
- ``KEYLOGGER_EVENT_PORT``    raw TCP event port       (default: 5000)
- ``KEYLOGGER_HTTP_PORT``     dashboard HTTP port      (default: 8000)
- ``KEYLOGGER_BUFFER_SIZE``   socket receive buffer    (default: 4096)
- ``KEYLOGGER_LOG_FILE``      log file name in temp dir (default: keylogger_events.jsonl)
"""

import os
import tempfile

HOST = os.getenv("KEYLOGGER_HOST", "127.0.0.1")
EVENT_PORT = int(os.getenv("KEYLOGGER_EVENT_PORT", "5000"))
HTTP_PORT = int(os.getenv("KEYLOGGER_HTTP_PORT", "8000"))
BUFFER_SIZE = int(os.getenv("KEYLOGGER_BUFFER_SIZE", "4096"))
LOG_FILE = os.path.join(
    tempfile.gettempdir(),
    os.getenv("KEYLOGGER_LOG_FILE", "keylogger_events.jsonl"),
)

# Key names that terminate the program (keyboard library naming).
STOP_KEYS = frozenset({"esc"})
