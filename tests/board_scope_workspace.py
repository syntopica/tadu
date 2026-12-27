from board_js import js_card

WORKSPACE = {
    "organizations": [
        {"id": "pp", "name": "Paper Lantern"},
        {"id": "br", "name": "Blue Kite"},
        {"id": "at", "name": "Amber Works"},
    ],
    "projects": [
        {
            "key": "gtm",
            "name": "Verdant CRM",
            "repositories": ["gtm", "gtm-web"],
            "roles": [{"role": "company", "org": "pp"}, {"role": "client", "org": "at"}],
        },
        {
            "key": "joy",
            "name": "10 Songs",
            "repositories": ["joy"],
            "roles": [{"role": "company", "org": "pp"}],
        },
        {
            "key": "tele",
            "name": "Tandem",
            "repositories": ["tele"],
            "roles": [{"role": "company", "org": "br"}],
        },
        {"key": "lone", "name": "Lone", "repositories": ["lone-repo"], "roles": []},
    ],
    "repositories": [
        {"key": key} for key in ("gtm", "gtm-web", "joy", "tele", "lone-repo", "misc")
    ],
}
PLACES = [
    ("gtm", "gtm", "backlog"),
    ("gtm", "gtm", "blocked"),
    ("gtm", "gtm", "done"),
    ("gtm", "gtm-web", "in_progress"),
    ("gtm", "gtm-web", "cancelled"),
    ("joy", "joy", "backlog"),
    ("tele", "tele", "blocked"),
    (None, "misc", "backlog"),
    ("lone", "lone-repo", "ready"),
]
CARDS = [
    js_card(column, key=f"k{at}", project=project, repository=repository)
    for at, (project, repository, column) in enumerate(PLACES)
]
