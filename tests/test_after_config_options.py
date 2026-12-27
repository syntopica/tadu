from tadu.after_config_options import after_config_options


def test_the_config_options_are_skipped() -> None:
    assert after_config_options(["--no-config", "close", "--config", "x"]) == [
        "close",
        "--config",
        "x",
    ]
    assert after_config_options(["--config", "my file", "--config=a", "add"]) == ["add"]
    assert after_config_options(["--config"]) == []
    assert after_config_options([]) == []
