import io
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import pytest
from golden_clock import golden_clock
from golden_result import GoldenResult
from golden_tree import golden_tree

from tadu.cli import main


def run_golden(repo: Path, argv: list[str]) -> GoldenResult:
    """Run one tadu command in repo with a fixed clock and ids; its exit, output and files."""
    out, err = io.StringIO(), io.StringIO()
    with golden_clock(), pytest.MonkeyPatch.context() as patch:
        patch.chdir(repo)
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
    return GoldenResult(code, out.getvalue(), err.getvalue(), golden_tree(repo))
