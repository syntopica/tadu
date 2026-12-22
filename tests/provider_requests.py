"""The requests the fake provider got."""

import json

from source_checkouts import SourceWorkspace


def provider_requests(work: SourceWorkspace) -> list[dict[str, object]]:
    path = work.provider / "requests.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
