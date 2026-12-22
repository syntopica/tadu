import pytest

from tadu.settle_exit import settle_exit
from tadu.settle_row import SettleRow

DONE = SettleRow("completed", person=False, detail="")
DUE = SettleRow("due", person=True, detail="")


@pytest.mark.parametrize(
    ("rows", "ends", "code"),
    [
        ([], "ran", 0),
        ([DONE], "ran", 0),
        ([DONE, DUE], "ran", 1),
        ([DUE], "stopped", 2),
        ([], "stopped", 2),
    ],
)
def test_the_status(rows: list[SettleRow], ends: str, code: int) -> None:
    assert settle_exit(rows, failed=ends == "stopped") == code
