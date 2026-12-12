from tadu.fact_list_problems import fact_list_problems


def test_notes_and_links_hold_strings() -> None:
    assert fact_list_problems({"notes": ["a"], "links": []}) == ()
    assert fact_list_problems({}) == ()
    assert fact_list_problems({"notes": [1, "a"], "links": "u"}) == (
        "notes[0]: must be a string",
        "links: must be a list of strings",
    )
