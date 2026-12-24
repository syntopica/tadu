from tadu.fetched_env import FETCHED_ENV


def test_no_replacements_and_no_fetch_or_question_of_its_own() -> None:
    assert FETCHED_ENV == {
        "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_TERMINAL_PROMPT": "0",
    }
