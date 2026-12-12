COMMANDS: dict[str, list[str]] = {
    "doctor": ["doctor", "."],
    "doctor_json": ["doctor", ".", "--json"],
    "prime": ["prime", "."],
    "list_json": ["list", "--json"],
    "show": ["show", "{id}"],
    "ready": ["ready"],
    "fmt": ["fmt"],
    "fmt_write": ["fmt", "--write"],
    "add": ["add", "--title", "X", "--category", "general", "--type", "untriaged", "--write"],
    "add_markdown": ["add", "--title", "X", "--category", "General", "--write"],
    "close": ["close", "--id", "{id}", "--evidence", "E", "--write"],
    "set": ["set", "{id}", "priority=urgent", "--write"],
}
