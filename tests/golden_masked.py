from pathlib import Path


def masked(text: str, repo: Path) -> str:
    return text.replace(str(repo.resolve()), "<repo>").replace(str(repo), "<repo>")
