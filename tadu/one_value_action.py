"""The argparse action of an option with two names."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, override

if TYPE_CHECKING:
    from collections.abc import Sequence


class OneValueAction(argparse.Action):
    """Stores the value, and refuses another one: which name was meant cannot be told."""

    @override
    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: str | Sequence[object] | None,
        option_string: str | None = None,
    ) -> None:
        """Keep the first value; the same one given again is accepted."""
        if getattr(namespace, self.dest, None) not in (None, values):
            raise argparse.ArgumentError(self, "given twice with different values; give one")
        setattr(namespace, self.dest, values)
