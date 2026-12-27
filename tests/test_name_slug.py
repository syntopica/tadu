from tadu.name_slug import name_slug


def test_a_name_becomes_a_slug() -> None:
    assert name_slug("Launch week!") == "launch-week"
    assert name_slug("***") == ""
