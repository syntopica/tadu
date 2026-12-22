from tadu.linked_task import LinkedTask
from tadu.source_link import SourceLink

LINK = SourceLink(
    "0b6f.json",
    "mail:a",
    "r1",
    (
        LinkedTask(
            "shop",
            "t-22222222-2222-4222-8222-222222222222",
            "urn:uuid:11111111-1111-4111-8111-111111111111",
        ),
    ),
    None,
)
