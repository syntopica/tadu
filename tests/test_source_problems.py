import pytest

from tadu.source_problems import source_problems

DOC: dict[str, object] = {"kind": "document", "path": "a.pdf", "sha256": "b" * 64, "quote": "q"}


def test_clean_document_with_checks() -> None:
    assert source_problems({**DOC, "checks": {"hash": "ok", "quote": "found"}}) == ()


@pytest.mark.parametrize(
    "source",
    [
        {"kind": "statute", "citation": "c", "article": "1", "version_date": "2026-01-01"},
        {"kind": "ruling", "court": "c", "date": "2026-01-01", "number": "7"},
        {"kind": "ruling", "court": "c", "date": "2026-01-01", "ecli": "E"},
        {"kind": "url", "url": "u", "retrieved": "2026-01-01", "quote": "q"},
        {
            "kind": "message",
            "channel": "chat",
            "id": "1",
            "date": "2026-01-01",
            "from": "a",
            "quote": "q",
        },
        {"kind": "attestation", "by": "a", "date": "2026-01-01", "quote": "q"},
    ],
)
def test_clean_kinds(source: dict[str, object]) -> None:
    assert source_problems(source) == ()


def test_unknown_kind() -> None:
    assert source_problems({"kind": "rumour"})[0].startswith("kind: must be one of")
    assert source_problems({})[0].startswith("kind:")


def test_missing_and_blank_fields() -> None:
    assert source_problems({"kind": "document", "path": " ", "sha256": "b" * 64}) == (
        "path: required",
        "quote: required",
    )


def test_dates_and_hash_shapes() -> None:
    got = source_problems(
        {**DOC, "sha256": "XYZ"} | {"kind": "url", "url": "u", "retrieved": "2026-02-30"}
    )
    assert "retrieved: must be a real day YYYY-MM-DD" in got
    assert "sha256: must be 64 lowercase hex digits" in got


def test_ruling_needs_ecli_or_number() -> None:
    assert source_problems({"kind": "ruling", "court": "c", "date": "2026-01-01"}) == (
        "ecli: required unless number is given",
    )


def test_message_channel() -> None:
    base = {"kind": "message", "id": "1", "date": "2026-01-01", "from": "a", "quote": "q"}
    assert source_problems({**base, "channel": "fax"}) == ("channel: must be mail or chat",)


def test_checks_shapes() -> None:
    assert source_problems({**DOC, "checks": {"hash": "no", "quote": "found"}}) == (
        "checks.hash: must be ok",
    )
    assert source_problems(
        {"kind": "attestation", "by": "a", "date": "2026-01-01", "quote": "q", "checks": {}}
    ) == ("checks: only on a document source",)


def test_unhashable_kind_is_a_problem() -> None:
    assert source_problems({"kind": ["document"]})[0].startswith("kind: must be one of")


def test_checks_on_a_hashed_ruling_only() -> None:
    checks = {"hash": "ok", "quote": "found"}
    ruling: dict[str, object] = {
        "kind": "ruling",
        "court": "c",
        "date": "2026-01-01",
        "number": "7",
    }
    hashed = {**ruling, "path": "r.pdf", "sha256": "c" * 64, "checks": checks}
    assert source_problems(hashed) == ()
    assert source_problems({**hashed, "checks": {"hash": "no", "quote": "found"}}) == (
        "checks.hash: must be ok",
    )
    assert source_problems({**ruling, "checks": checks}) == ("checks: only on a document source",)
