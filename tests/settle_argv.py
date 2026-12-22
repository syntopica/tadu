"""The command line of a settle run in a test."""

from source_checkouts import SourceWorkspace


def settle_argv(work: SourceWorkspace, *extra: str) -> list[str]:
    return ["settle", "--workspace", str(work.root), *extra]
