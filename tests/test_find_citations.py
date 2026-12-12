from tadu.find_citations import find_citations


def test_citations_and_allow_markers_with_line_numbers() -> None:
    text = (
        "intro\n"
        "see [[fact:f-3b1e6a52]] and [[fact:f-3b1e6a52-9c0d-4e7f-8a11-6d2c4b7e9f01]]\n"
        "\n"
        "still awaited <!-- tadu:allow f-3b1e6a52 -->\n"
    )
    assert find_citations(text) == (
        (2, "f-3b1e6a52", False),
        (2, "f-3b1e6a52-9c0d-4e7f-8a11-6d2c4b7e9f01", False),
        (4, "f-3b1e6a52", True),
    )


def test_an_empty_citation_is_not_an_allow_marker() -> None:
    assert find_citations("[[fact:]] <!--tadu:allow  x-->") == ((1, "", False), (1, "x", True))


def test_no_markers() -> None:
    assert find_citations("") == ()
    assert find_citations("[[task:x]] <!-- other -->") == ()
