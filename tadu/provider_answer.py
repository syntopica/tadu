"""Ask a provider one thing."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.parse_json import parse_json
from tadu.program_error import ProgramError
from tadu.provider_error import ProviderError
from tadu.run_program import run_program
from tadu.shown_text import shown_text

if TYPE_CHECKING:
    from tadu.provider import Provider


def provider_answer(provider: Provider, request: dict[str, object]) -> dict[str, object]:
    """Run the command in a new empty directory; ProviderError unless it answers protocol 1."""
    label = f"provider {provider.name}"
    # writes: an empty scratch directory for the program, never a backlog
    with tempfile.TemporaryDirectory(prefix="tadu-provider-", ignore_cleanup_errors=True) as folder:
        try:
            done = run_program(
                provider.command, Path(folder), json.dumps(request).encode(), seconds=60
            )
        except ProgramError as error:
            msg = shown_text(f"{label}: {error}")
            raise ProviderError(msg, silent=not error.flooded) from error
    if done.code != 0:
        msg = f"{label}: exit status {done.code}: {done.err.decode(errors='replace')}"
        raise ProviderError(shown_text(msg))
    try:
        answer: object = parse_json(done.out.decode())
        json.dumps(answer, ensure_ascii=False).encode()  # a lone surrogate cannot be written
    except ValueError as error:
        msg = shown_text(f"{label}: the answer is not JSON in UTF-8: {error}")
        raise ProviderError(msg) from error
    if isinstance(answer, dict):
        protocol = answer.get("protocol")
        if type(protocol) is int and protocol == 1:
            return answer
    msg = f"{label}: the answer is not an object with protocol 1"
    raise ProviderError(msg)
