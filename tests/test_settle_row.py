from tadu.settle_row import SettleRow


def test_the_fields() -> None:
    row = SettleRow("due", person=True, detail="why")
    assert (row.code, row.person, row.detail) == ("due", True, "why")
