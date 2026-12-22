"""A provider for tests: its items live in state.json beside this script."""

import json
import sys
from pathlib import Path

folder = Path(__file__).parent
state = json.loads((folder / "state.json").read_text())
request = json.load(sys.stdin)
with (folder / "requests.jsonl").open("a") as log:
    log.write(json.dumps(request) + "\n")
items = state["items"]
if state["answer"] is not None:
    sys.stdout.buffer.write(state["answer"].encode("utf-8", "surrogateescape"))
elif request["operation"] == "get":
    found = [{"id": i, **items.get(i, {"state": "missing"})} for i in request["ids"]]
    sys.stdout.write(json.dumps({"protocol": 1, "items": found}))
else:
    item = items[request["id"]]
    answer = {"protocol": 1, "result": "changed"}
    # someone decided on it between the `get` and this call
    if item.pop("moves", False):
        item["revision"] += "+"
    if "refuse" in item:
        answer = {"protocol": 1, "result": "refused", "reason": item["refuse"]}
    elif item["revision"] == request["revision"]:
        item.update(state="completed", revision=item["revision"] + "+")
        answer["result"] = "completed"
    (folder / "state.new").write_text(json.dumps(state))
    (folder / "state.new").replace(folder / "state.json")
    # the item is completed and the answer is lost
    if item.pop("crash", False):
        sys.exit(1)
    sys.stdout.write(json.dumps(answer))
sys.exit(state["exit_code"])
