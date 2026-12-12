from tadu.fact_folder import FACT_FOLDER


def test_claimed_is_open_and_the_rest_closed() -> None:
    assert FACT_FOLDER == {
        "claimed": "open",
        "verified": "closed",
        "refuted": "closed",
        "dropped": "closed",
    }
