from tadu.git_log_format import GIT_LOG_FORMAT, LOG_ENCODING


def test_nul_separated_fields_in_utf_8() -> None:
    assert GIT_LOG_FORMAT == "--format=%H%x00%P%x00%aI%x00%an%x00%s"
    assert LOG_ENCODING == "--encoding=UTF-8"
