<p align="center">
  <img src="https://i.imgur.com/MQqpAwP.gif" width="450" alt="Yuki Nagato typing">
</p>

<h1 align="center">Educational Python Keylogger</h1>

<p align="center">
  A simple Python project demonstrating keyboard event capture, TCP socket communication and multithreading.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/License-MIT-success?style=for-the-badge">
  <img src="https://img.shields.io/badge/Purpose-Educational-red?style=for-the-badge">
  <img src="https://img.shields.io/badge/Platform-Windows%2FLinux-0078D6?style=for-the-badge">
</p>

<p align="center">
  <img src="https://img.shields.io/github/last-commit/shwdaniel7/python-keylogger?style=for-the-badge">
  <img src="https://img.shields.io/github/stars/shwdaniel7/python-keylogger?style=for-the-badge">
  <img src="https://img.shields.io/github/repo-size/shwdaniel7/python-keylogger?style=for-the-badge">
</p>

<p align="center">
  made by <strong>shwdaniel7</strong> • <a href="https://github.com/shwdaniel7">@shwdaniel7</a>
</p>

---

> [!WARNING]
> This repository was created **exclusively for educational purposes**.
>
> The goal of this project is to demonstrate how keyboard event capture, TCP socket communication and multithreading work in Python.
>
> This project **is not intended for malicious use** and was intentionally developed without persistence, stealth techniques, privilege escalation, antivirus evasion or any functionality commonly associated with real-world malware.
>
> Please use this project only on systems you own or have explicit authorization to test.

---

# 📖 About

This repository was created while studying **Python** and **Cybersecurity**.

Instead of replicating real-world malware, this project focuses on explaining the internal logic behind a basic keylogger using clean and readable code.

The objective is to better understand how keyboard monitoring works and how defensive solutions can identify this type of behavior.

---

# ✨ Features

* ⌨️ Keyboard event capture via a low-level hook (`keyboard.on_press`)
* 🕒 Timestamped logging with timezone offset
* 🔌 Raw TCP socket communication with JSON-lines framing
* 🧵 Multithreaded architecture (hook → queue → sender → server)
* 📄 Temporary log storage (single writer, the event server)
* 🌐 Local HTTP dashboard for browser visualization
* 🛑 Graceful shutdown on **ESC** or **Ctrl+C**

---

# 📂 Project Structure

```text
.
├── main.py            # entry point (wires everything together)
├── config.py          # constants + environment variables
├── protocol.py        # JSON-lines wire protocol (encode/decode)
├── keylogger.py       # keyboard hook → queue → TCP sender
├── server.py          # raw TCP event receiver + persistence
├── http_server.py     # local HTTP server for the dashboard
├── index.html         # browser dashboard
├── tests/             # pytest suite (protocol, server, HTTP, keylogger)
├── requirements.txt   # runtime dependency
├── pyproject.toml     # packaging, lint & test configuration
├── LICENSE
├── README.md
└── .gitignore
```

---

# 🔄 Workflow

```text
Keyboard press
      │
      ▼
keylogger.py  (hook callback — never blocks)
      │                │
      │                ▼
      │        thread-safe Queue
      │                │
      ▼                ▼
   (ESC/Ctrl+C)   sender thread
        │               │
        ▼               ▼
   clean shutdown   TCP socket (JSON-lines)
                         │
                         ▼
                   server.py
                         │
                         ▼
              Event log file (temp dir)
                         │
                         ▼
              http_server.py  →  browser dashboard
```

The hook callback only enqueues events (it must return quickly on Windows).
A dedicated sender thread drains the queue and forwards events to the event
server, retrying with a bounded buffer when the server is unavailable. The
event server is the **single writer** of the log file, so concurrent access
cannot corrupt it.

---

# 🚀 Installation

Clone the repository:

```bash
git clone https://github.com/shwdaniel7/python-keylogger.git
cd python-keylogger
```

Install the runtime dependency:

```bash
pip install -r requirements.txt
```

Run the project:

```bash
python main.py
```

Open the dashboard in your browser:

```text
http://127.0.0.1:8000/
```

Press **ESC** (or **Ctrl+C** in the terminal) to stop cleanly.

> **Note for Linux users:** the `keyboard` package requires **root privileges**
> to install the low-level hook (`sudo python main.py`). You may also need
> the `python3-dev` system package. On headless/WSL systems there is no
> display server, so the hook will not work.

---

# ⚙️ Configuration

All settings can be overridden with environment variables:

| Variable                 | Default                          | Description                |
| ------------------------ | -------------------------------- | -------------------------- |
| `KEYLOGGER_HOST`         | `127.0.0.1`                      | Interface to bind on       |
| `KEYLOGGER_EVENT_PORT`   | `5000`                           | Raw TCP event port         |
| `KEYLOGGER_HTTP_PORT`    | `8000`                           | Dashboard HTTP port        |
| `KEYLOGGER_LOG_FILE`     | `keylogger_events.jsonl`         | Log file name (temp dir)   |
| `KEYLOGGER_BUFFER_SIZE`  | `4096`                           | Socket receive buffer      |

Example:

```bash
KEYLOGGER_EVENT_PORT=6000 KEYLOGGER_HTTP_PORT=9000 python main.py
```

The log file is written to your system temporary directory (e.g.
`%TEMP%` on Windows, `/tmp` on Linux).

---

# 🧪 Development

Install the project in editable mode with the test extras:

```bash
pip install -e ".[test]"
```

Run the checks locally:

```bash
ruff check .
pytest -q
```

A CI workflow (GitHub Actions) runs lint, compilation and tests on
Ubuntu and Windows for Python 3.10 and 3.12.

---

# 🛡️ Limitations

This project intentionally **does not** implement techniques commonly found in real-world malware.

* Localhost communication only (`127.0.0.1`)
* No persistence
* No process injection
* No privilege escalation
* No stealth techniques
* No antivirus evasion
* No obfuscation
* No encryption
* No remote C2 server
* No external data exfiltration

These limitations are intentional and keep the project focused on learning and transparency.

---

# 📚 Technologies

* Python 3.10+
* keyboard
* socket (raw TCP)
* threading + queue
* http.server (stdlib)
* tempfile
* datetime (timezone-aware)
* pytest + ruff

---

# ⚖️ Legal Notice

Running keyloggers against systems or users without explicit authorization may violate local laws.

This repository is provided exclusively for educational and research purposes.

The author assumes no responsibility for any misuse of this software.

---

<p align="center">
  <b>made by shwdaniel7</b>
</p>