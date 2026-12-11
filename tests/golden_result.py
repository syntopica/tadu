from dataclasses import dataclass


@dataclass(frozen=True)
class GoldenResult:
    """One command's exit status, output, and the repository's files afterwards."""

    exit: int
    stdout: str
    stderr: str
    tree: dict[str, str]
