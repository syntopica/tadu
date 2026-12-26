import re

import pytest

from tadu.has_nested_quantifier import has_nested_quantifier

NESTED = [
    "(a+)+$",
    "(a*)*",
    r"(\w+\s?)+$",
    "(?:a+)+",
    "(a+){2,}",
    "(x|(a+)+)",
    "(?i:(a+)+)",
    "(?=(a+)+)b",
    "(?!(a+)+)b",
    "(a)?(?(1)(b+)+|c)",
    "(?>(a+)+)",
    "(a++(b+)+)",
    "(?:(a+)+)*?",
    "(a+?)+",
    "(a|aa)+$",
    "(?:ab|ba|a)*$",
    r"(?:\w\w|ab)+",
    "a*a*a*Z",
    r"(\w+\w+)b",
]
SAFE = [
    "(awaiting|pending|waiting for|still expect).{0,80}(letter|report)",
    "(letter|report).{0,80}(pending|awaited)",
    "(a++)+",
    "(?>a+)+",
    "(a+)?",
    "(a+){1}",
    "a+b*c?",
    "a*b*",
    "a++a+",
    "a?a*",
    "(a|aa)",
    "(?>a|aa)+",
    "(?:letter |report )+",
    "(?:a|b)+",
    "(?:the )?letter",
    "(a)?(?(1)b|c)",
    "x{2,3}",
    "(?=a+)b",
    "",
]


@pytest.mark.parametrize("pattern", NESTED)
def test_nested_quantifiers_are_found(pattern: str) -> None:
    assert has_nested_quantifier(pattern)


@pytest.mark.parametrize("pattern", SAFE)
def test_other_patterns_are_not(pattern: str) -> None:
    assert not has_nested_quantifier(pattern)


def test_a_pattern_that_does_not_compile_is_re_error() -> None:
    with pytest.raises(re.error):
        has_nested_quantifier("(")
