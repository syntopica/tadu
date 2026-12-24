import pytest

from tadu.with_gained_lines import with_gained_lines

BODY = ["", "  ID: t-1", "", "  ```sh", "  make", "  ```"]
PROOF = ["  - Result: Done", "  - Evidence: CI"]
GAINED = ["", "  Then the docs.", "", "  ```sh", "  make docs", "  ```"]


@pytest.mark.parametrize(
    ("recorded", "item", "whole"),
    [
        ([*BODY, *PROOF], BODY, [*BODY, *PROOF]),
        ([*BODY, *PROOF], [*BODY, *GAINED], [*BODY, *GAINED, *PROOF]),
        ([*BODY, *GAINED, *PROOF], [*BODY, *GAINED], [*BODY, *GAINED, *PROOF]),
        (["  a", "  c", *PROOF], ["  a", "  b", "  c"], ["  a", "  b", "  c", *PROOF]),
        (["  old", *PROOF], ["  new"], ["  old", "  new", *PROOF]),
        ([*BODY, *PROOF], ["", "  ID: t-1"], [*BODY, *PROOF]),
        (["  a"], ["  a", "", "  a"], ["  a", "", "  a"]),
    ],
    ids=["same", "blocks", "again", "between", "changed", "shorter", "repeated"],
)
def test_nothing_is_lost_or_written_twice(
    recorded: list[str], item: list[str], whole: list[str]
) -> None:
    assert with_gained_lines(recorded, item) == whole
