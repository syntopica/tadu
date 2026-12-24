"""The GitHub login a request is answered for, when it comes from a signed-in person."""

from __future__ import annotations

from contextvars import ContextVar

# Set around a tool call of a board that signs in with GitHub (see signed_in_call).
# load_local_config then takes `me` from the workspace's person with this login, or nobody,
# and never the `me` of the machine that serves the board. None: nobody signed in, as for the
# command line.
SIGNED_IN_LOGIN: ContextVar[str | None] = ContextVar("SIGNED_IN_LOGIN", default=None)
