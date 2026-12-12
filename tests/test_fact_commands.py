from importlib import import_module

from tadu.fact_commands import FACT_COMMANDS


def test_every_runner_module_holds_its_function() -> None:
    assert list(FACT_COMMANDS) == [
        "init",
        "add",
        "source",
        "set",
        "check",
        "verify",
        "refute",
        "drop",
        "list",
        "show",
        "cite",
    ]
    for module in FACT_COMMANDS.values():
        assert callable(getattr(import_module(f"tadu.{module}"), module))
