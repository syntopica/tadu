"""A port for a test that must know its number before a server listens on it."""

import secrets
import socket


def free_port() -> int:
    """A free port of 127.0.0.1 below the range the system hands out for port 0.

    One from that range could go to a test running at the same time before it is used.
    """
    while True:
        port = 20000 + secrets.randbelow(12000)
        with socket.socket() as probe:
            try:
                probe.bind(("127.0.0.1", port))
            except OSError:
                continue
        return port
