import pytest

from tadu.push_trigger import push_trigger


@pytest.mark.parametrize(
    "text",
    [
        "name: x\njobs: {}\n",
        "on:\n  pull_request:\n  workflow_dispatch:\njobs:\n  push:\n    steps: []\n",
        "on:\n  workflow_run:\n    workflows: [push-image]\njobs: {}\n",
    ],
)
def test_a_workflow_no_push_starts(text: str) -> None:
    assert push_trigger(text) is None


def test_the_settings_end_where_the_next_trigger_starts() -> None:
    text = "on:\n  push:\n    branches: [main]\n\n    tags: [v1]\n  pull_request:\n    paths: [a]\n"
    settings = push_trigger(text)
    assert settings is not None
    assert "branches: [main]" in settings
    assert "tags: [v1]" in settings
    assert "paths" not in settings


@pytest.mark.parametrize(
    "on", ["on: push\n", "on: [push, pull_request]\n", "'on':\n- push\n", "on:\n  push:\njobs:\n"]
)
def test_a_push_without_settings(on: str) -> None:
    assert push_trigger(on) is not None
