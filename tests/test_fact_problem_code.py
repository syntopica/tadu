import pytest

from tadu.fact_problem_code import fact_problem_code


@pytest.mark.parametrize(
    ("problem", "code"),
    [
        ("tripwires[0]: missing )", "V021"),
        ("tripwires: must be a list", "V001"),
        ("value: null needs supersedes and sources", "V017"),
        ("topic: not declared in the collection", "V005"),
        ("predicate: not declared in the collection", "V005"),
        ("value: must be of type date", "V005"),
        ("subject: must be a slug", "V001"),
        ("seal: must be sha256: and 64 lowercase hex digits", "V001"),
    ],
)
def test_code_of_each_problem(problem: str, code: str) -> None:
    assert fact_problem_code(problem) == code
