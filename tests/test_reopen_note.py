from tadu.reopen_note import reopen_note


def test_evidence_with_an_empty_first_line_is_kept() -> None:
    closed: dict[str, object] = {"state": "done", "closed": "2026-11-01"}
    head = ["Reopened 2026-11-04: Again.", "- Was done, closed 2026-11-01."]
    closed["evidence"] = ["", "CI green", "By hand"]
    assert reopen_note(closed, "Again.", "2026-11-04") == [
        *head,
        "- Evidence:",
        "  CI green",
        "  By hand",
    ]
    closed["evidence"] = [""]
    assert reopen_note(closed, "Again.", "2026-11-04") == head
