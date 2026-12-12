from datetime import date
from pathlib import Path

from claimed_fact import claimed_fact
from fact_context import fact_context
from sample_fact_tree import A, B, C
from sealed_fact import sealed_fact

from tadu.fact_stale_findings import fact_stale_findings
from tadu.sound_fact_files import sound_fact_files


def test_stale_current_fact_only(tmp_path: Path) -> None:
    facts = [
        sealed_fact(A, review_after="2026-12-11"),
        sealed_fact(B, subject="b", review_after="2026-12-12"),
        claimed_fact(C, review_after="2020-01-01"),
    ]
    collection, files, index = fact_context(tmp_path, facts)
    found = fact_stale_findings(sound_fact_files(files, collection), index, date(2026, 12, 12))
    assert [(f.code, f.severity, Path(f.path).stem) for f in found] == [("V013", "warning", A)]
