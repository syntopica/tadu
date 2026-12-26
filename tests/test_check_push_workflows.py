from pathlib import Path

from tadu.check_push_workflows import check_push_workflows


def test_a_repository_without_workflows_has_none(tmp_path: Path) -> None:
    assert check_push_workflows(tmp_path) == ()


def test_each_workflow_a_backlog_push_starts_is_reported(tmp_path: Path) -> None:
    folder = tmp_path / ".github" / "workflows"
    folder.mkdir(parents=True)
    (folder / "deploy.yml").write_text("on:\n  push:\n    branches: [main]\n")
    (folder / "ci.yaml").write_text("on: push\n")
    (folder / "quiet.yml").write_text("on:\n  push:\n    paths-ignore: ['.tadu/**']\n")
    found = check_push_workflows(tmp_path)
    assert [(f.code, f.severity, Path(f.path).name) for f in found] == [
        ("P001", "warning", "ci.yaml"),
        ("P001", "warning", "deploy.yml"),
    ]
