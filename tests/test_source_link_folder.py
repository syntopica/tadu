from tadu.source_link_folder import SOURCE_LINK_FOLDER


def test_the_folder_beside_the_workspace_file() -> None:
    assert SOURCE_LINK_FOLDER == "source-links"
