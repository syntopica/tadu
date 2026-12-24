"""The page with one change to make, for the tests of its dialog."""

import json

from board_js import board_js
from fake_dom import FAKE_DOM

CARDS_PAYLOAD = {
    "cards": [],
    "workspace": {"organizations": [], "projects": [], "repositories": []},
    "workspace_id": "w",
    "views": [],
    "columns": [],
    "generated_at": "g2",
}
SETUP = """
window.sessionStorage.setItem("tadu_board_token", "secret");
const { store } = await load("store.js");
store.payload = { workspace_id: "w", allow: "write", generated_at: "g1" };
const SPEC = {
  title: "Block: Fix it",
  operation: "mark",
  args: { id: "k1", repository: "shop", state: "blocked" },
  fields: [
    { name: "note", label: "What blocks it", input: "text", choices: [], hint: "a paragraph", required: true, value: "" },
    { name: "priority", label: "Priority", input: "select", choices: ["high", "low"], hint: "", required: false, value: "low" },
  ],
};
"""


def run_change_dialog(script: str) -> object:
    data = f"const CARDS_PAYLOAD = {json.dumps(CARDS_PAYLOAD)};\n"
    return board_js(FAKE_DOM + data + SETUP + script)
