"""Shared fixtures and helpers for the test suite."""

import socket

import pytest


def _free_port() -> int:
    """Ask the OS for an available TCP port on localhost."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture
def free_port() -> int:
    """A currently available port on 127.0.0.1."""
    return _free_port()
