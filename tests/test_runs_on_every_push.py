import pytest

from tadu.runs_on_every_push import runs_on_every_push

JOBS = "\njobs:\n  a:\n    runs-on: ubuntu-latest\n"


@pytest.mark.parametrize(
    "on",
    [
        "on: push",
        "on: [push, pull_request]",
        "on:\n  push:\n    branches: [main]\n  workflow_dispatch:",
        "on:\n  push:\n    branches: [main]\n    tags: ['v*']",
        "on:\n  push:\n    branches: [main]\n    paths-ignore: ['docs/**']",
        "on:\n  push:\n    branches: [main] # not .tadu/ yet",
        "on:\n  push:\n    branches: [main]\n  pull_request:\n    paths: [src/**]",
    ],
)
def test_a_backlog_push_starts_it(on: str) -> None:
    assert runs_on_every_push(on + JOBS)


@pytest.mark.parametrize(
    "on",
    [
        "on: pull_request",
        "on:\n  workflow_dispatch:\n  schedule:\n    - cron: '0 4 * * *'",
        "on:\n  push:\n    tags: ['v*']",
        "on:\n  push:\n    branches: [release/2026-12-24]",
        "on:\n  push:\n    branches: [main]\n    paths:\n      - apps/crm/**",
        "on:\n  push:\n    branches: [main]\n    paths-ignore:\n      - '.tadu/**'",
    ],
)
def test_a_backlog_push_does_not_start_it(on: str) -> None:
    assert not runs_on_every_push(on + JOBS)


@pytest.mark.parametrize("run", ["backlog=(.tadu)", "bash classify_backlog_change.sh"])
def test_a_job_that_classifies_the_change_is_enough(run: str) -> None:
    assert not runs_on_every_push(f"on: push{JOBS}    steps:\n      - run: {run}\n")
