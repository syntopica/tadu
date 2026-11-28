from pathlib import Path


def write_files(root: Path, files: dict[str, str]) -> None:
    """Write the files (relative to root; "" removes one)."""
    for name, text in files.items():
        path = root / name
        if text:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        else:
            path.unlink()
