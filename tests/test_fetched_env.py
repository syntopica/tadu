from tadu.fetched_env import FETCHED_ENV


def test_local_replacements_are_off() -> None:
    assert FETCHED_ENV == {"GIT_NO_REPLACE_OBJECTS": "1"}
