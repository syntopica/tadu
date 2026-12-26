from pathlib import Path

from tadu.check_vercel_build import check_vercel_build


def test_a_repository_without_vercel_has_none(tmp_path: Path) -> None:
    assert check_vercel_build(tmp_path) == ()


def test_a_linked_project_needs_an_ignore_command_for_the_backlog(tmp_path: Path) -> None:
    (tmp_path / ".vercel").mkdir()
    (tmp_path / ".vercel" / "project.json").write_text("{}")
    assert [(f.code, f.severity) for f in check_vercel_build(tmp_path)] == [("P002", "warning")]
    (tmp_path / "vercel.json").write_text('{"ignoreCommand": "git diff --quiet HEAD^ HEAD"}')
    assert len(check_vercel_build(tmp_path)) == 1
    (tmp_path / "vercel.json").write_text(
        """{"ignoreCommand": "git diff --quiet HEAD^ HEAD -- . ':(exclude).tadu'"}"""
    )
    assert check_vercel_build(tmp_path) == ()
