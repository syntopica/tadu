import pytest

from tadu.only_release_branches import only_release_branches


@pytest.mark.parametrize(
    "push",
    [
        "\n    branches: [release/2026-12-24]",
        "\n    branches: ['release/**', releases/next]\n    tags: ['v*']",
        "\n    branches:\n      - release-1\n      - 'release/2'\n",
        "{branches: [release/1]}",
        "\n    'branches': [release/1]\n    'tags': [v1]",
        "\n    branches: ['release/**', '!release/old']",
        "\n    branches: ['release/a,b']",
    ],
)
def test_release_branches_alone(push: str) -> None:
    assert only_release_branches(push)


@pytest.mark.parametrize(
    "push",
    [
        "",
        "\n    tags: ['v*']",
        "\n    branches: []",
        "\n    branches: [main, release/1]",
        "\n    branches:\n      - release/1\n      - main\n",
        "\n    branches: ['**', '!release/1']",
        "\n    branches: [released]",
        "\n    branches: ['!release/1']",
        "\n    branches-ignore: [release/1]",
    ],
)
def test_any_other_branch(push: str) -> None:
    assert not only_release_branches(push)
