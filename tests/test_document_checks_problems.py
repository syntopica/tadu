from tadu.document_checks_problems import document_checks_problems


def test_clean_shapes() -> None:
    assert document_checks_problems({"hash": "ok", "quote": "found"}) == ()
    assert document_checks_problems({"hash": "ok", "quote": "unchecked", "reason": "image"}) == ()


def test_not_an_object() -> None:
    assert document_checks_problems("ok") == ("checks: must be an object",)


def test_bad_members() -> None:
    got = document_checks_problems({"hash": "bad", "quote": "maybe", "reason": 3, "extra": 1})
    assert [p.split(":")[0] for p in got] == [
        "checks.extra",
        "checks.hash",
        "checks.quote",
        "checks.reason",
    ]
