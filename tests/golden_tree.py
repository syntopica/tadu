from pathlib import Path


def golden_tree(repo: Path) -> dict[str, str]:
    """Every file under repo but git's own, by sorted relative path, as text."""
    files = sorted(
        path
        for path in repo.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(repo).parts
    )
    return {path.relative_to(repo).as_posix(): path.read_bytes().decode() for path in files}
