"""Record the terminal session of the README: `uv run docs/demo/record_demo.py`.

It runs the real commands in a new repository and draws what they print in
docs/images/demo.svg. The ids of the tasks are new each time.
"""

import os
import subprocess
import tempfile
from pathlib import Path

from terminal_svg import terminal_svg

IMAGE = Path(__file__).resolve().parents[1] / "images" / "demo.svg"
LABEL = (
    "A terminal: an agent takes a task with tadu, records a second bug it finds, closes the first "
    "with evidence, and the next session finds the second bug waiting"
)
BEFORE = r"""
git init -q . && git config user.name Ana && git config user.email ana@example.com
tadu init --write
echo '{"tadu": 2, "categories": {"webhooks": "Webhooks"}}' > .tadu/tadu.json
tadu add --title "Reject duplicate webhook deliveries" --type bug --kind task \
    --category webhooks --priority high --write
git add -A && git commit -qm "Start the backlog"
"""
SESSION = r"""
# An agent asks what it can do, and takes it
tadu next
tadu claim FIRST --as agent:claude --write

# It finds a second bug: recorded, not lost in the chat
tadu add --title "Retry webhook deliveries that time out" --type bug --kind task \
    --category webhooks --priority normal --discovered-from FIRST --write

# It closes the first one, and says how it knows
tadu close --id FIRST --result "A repeated delivery changes nothing" \
    --evidence "pytest tests/test_webhooks.py passes" --write

# The next session starts from here
tadu next
"""


def record_demo() -> None:
    """Run the session and write the image."""
    lines: list[tuple[str, str, float]] = []
    with tempfile.TemporaryDirectory() as folder:
        shop = Path(folder) / "shop"
        shop.mkdir()
        env = {**os.environ, "XDG_CONFIG_HOME": folder, "TADU_CACHE_DIR": f"{folder}/cache"}

        def run(command: str) -> list[str]:
            with (Path(folder) / "output").open("w+", encoding="utf-8") as output:
                shell = ["bash", "-ec", command]
                subprocess.run(shell, cwd=shop, env=env, stdout=output, stderr=output, check=True)
                output.seek(0)
                return output.read().splitlines()

        run(BEFORE)
        first = run("tadu next")[0].split()[0].removeprefix("shop:")
        typed = ""
        for line in SESSION.replace("FIRST", first).strip().split("\n"):
            if not line or line.startswith("#"):
                lines.append(("note", line, 1.2 if line else 0))
                continue
            lines.append(("command", line if typed else f"$ {line}", 0.3 if typed else 0.9))
            typed += line + "\n"
            if not line.endswith("\\"):
                lines += [("output", text, 0.1) for text in run(typed)]
                typed = ""
    IMAGE.write_text(terminal_svg(lines, LABEL), encoding="utf-8")


if __name__ == "__main__":
    record_demo()
