from pathlib import Path


def golden_tree(repo: Path) -> dict[str, str]:
    """Every file under repo, by sorted relative path, as text."""
    files = sorted(path for path in repo.rglob("*") if path.is_file())
    return {str(path.relative_to(repo)): path.read_bytes().decode() for path in files}
