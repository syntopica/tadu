"""The text of a PDF, or of one page of it, through pdftotext."""

from __future__ import annotations

import shutil
import subprocess
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def pdf_text(path: Path, page: int | None) -> tuple[str | None, str]:
    """Text and a reason; text is None when it cannot be read."""
    # writes: nothing; shutil.which only looks pdftotext up on PATH
    exe = shutil.which("pdftotext")
    if exe is None:
        return None, "no pdftotext"
    pages = [] if page is None else ["-f", str(page), "-l", str(page)]
    argv = [exe, "-layout", *pages, str(path), "-"]  # fixed options; the path follows its own slot
    try:
        run = subprocess.run(  # noqa: S603
            argv,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError):
        return None, "pdftotext failed"
    if run.returncode != 0:
        return None, "pdftotext failed"
    return (run.stdout, "") if run.stdout.strip() else (None, "no text layer")
