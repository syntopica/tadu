def task(number: int, title: str, state: str, **extra: object) -> dict[str, object]:
    return {
        "tadu": 2,
        "id": f"t-00000000-0000-4000-8000-000000000{number}",
        "title": title,
        "state": state,
        "category": "core",
        "type": "feature",
        "priority": "normal",
        "created": "2026-11-01",
        **extra,
    }
