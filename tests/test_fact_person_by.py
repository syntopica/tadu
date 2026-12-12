import pytest

from tadu.fact_person_by import fact_person_by
from tadu.fact_write_error import FactWriteError


def test_a_person_is_trimmed() -> None:
    assert fact_person_by(" owner ") == "owner"


@pytest.mark.parametrize("text", ["", "  ", "agent:claude", " Agent:x"])
def test_blank_and_agents_are_refused(text: str) -> None:
    with pytest.raises(FactWriteError) as refused:
        fact_person_by(text)
    assert refused.value.problems == ("by: must be a person, never agent:<name>",)
