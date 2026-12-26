from tadu.declared_vocabulary import declared_vocabulary


def test_declared_names_and_the_undecided_values() -> None:
    declared = declared_vocabulary(
        {"categories": {"ui": "Screens"}, "types": ["bug"], "milestones": ["v1"]}
    )
    assert declared == {
        "category": {"ui", "general"},
        "type": {"bug", "untriaged"},
        "milestone": {"v1"},
    }


def test_what_cannot_be_checked_is_left_out() -> None:
    assert declared_vocabulary({}) == {}
    declared = declared_vocabulary({"format": 2})
    assert list(declared) == ["type", "milestone"]
    assert "feature" in declared["type"]
