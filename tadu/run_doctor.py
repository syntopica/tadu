"""The doctor command."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.check_workspace_items import check_workspace_items
from tadu.doctor_lines import doctor_lines
from tadu.finding import Finding
from tadu.local_today import local_today
from tadu.newer_format_error import NewerFormatError
from tadu.root_findings import root_findings
from tadu.roots_fact_findings import roots_fact_findings
from tadu.stopped_move_findings import stopped_move_findings
from tadu.two_backlogs_error import TwoBacklogsError

if TYPE_CHECKING:
    from datetime import date


def run_doctor(
    paths: tuple[str, ...],
    *,
    as_json: bool,
    workspace: str | None = None,
    today: date | None = None,
) -> int:
    """Print the findings of every root (`doctor_lines`); exit 1 when any is an error."""
    findings: list[Finding] = []
    for raw in paths:
        try:
            findings += root_findings(Path(raw))
        except (NewerFormatError, TwoBacklogsError) as error:
            if len(paths) == 1:
                raise
            code = "C007" if isinstance(error, NewerFormatError) else "C009"
            findings.append(Finding(code, "error", raw, 0, str(error)))
    findings += stopped_move_findings(paths)
    findings += roots_fact_findings(paths, today or local_today())
    if workspace is not None and today is not None:
        findings += check_workspace_items(Path(workspace), today)
    for line in doctor_lines(findings, as_json=as_json):
        print(line)
    return 1 if any(finding.severity == "error" for finding in findings) else 0
