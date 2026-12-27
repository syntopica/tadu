from pathlib import Path

from tadu.organization_entry import OrganizationEntry
from tadu.project_entry import ProjectEntry
from tadu.repository_entry import RepositoryEntry
from tadu.workspace import Workspace
from tadu.workspace_structure import workspace_structure


def test_names_membership_and_roles_in_file_order() -> None:
    workspace = Workspace(
        Path("/w"),
        (RepositoryEntry("web", None), RepositoryEntry("api", "https://x/api")),
        (
            ProjectEntry(
                "gtm", "Verdant CRM", ("web", "api"), (("company", "pp"), ("client", "at"))
            ),
        ),
        (OrganizationEntry("pp", "Paper Lantern"), OrganizationEntry("at", "Amber Works")),
        (),
    )
    assert workspace_structure(workspace) == {
        "organizations": [
            {"id": "pp", "name": "Paper Lantern"},
            {"id": "at", "name": "Amber Works"},
        ],
        "projects": [
            {
                "key": "gtm",
                "name": "Verdant CRM",
                "repositories": ["web", "api"],
                "roles": [{"role": "company", "org": "pp"}, {"role": "client", "org": "at"}],
            }
        ],
        "repositories": [{"key": "web", "access": "admin"}, {"key": "api", "access": "admin"}],
    }


def test_repositories_only() -> None:
    workspace = Workspace(Path("/w"), (RepositoryEntry("web", None),), (), (), ())
    assert workspace_structure(workspace) == {
        "organizations": [],
        "projects": [],
        "repositories": [{"key": "web", "access": "admin"}],
    }
