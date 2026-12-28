import json
import re
from pathlib import Path

# Windows separates the parts with a backslash, two of them inside JSON.
PATH = re.compile(r"(?:<repo>|\.tadu|facts)(?:\\{1,2}[\w.<>-]+)+")


def masked(text: str, repo: Path) -> str:
    """The text with the folder as `<repo>`, and the paths under it written with `/`."""
    for path in (str(repo.resolve()), str(repo)):
        text = text.replace(json.dumps(path)[1:-1], "<repo>").replace(path, "<repo>")
    return PATH.sub(lambda path: re.sub(r"\\+", "/", path[0]), text)
