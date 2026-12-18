import pytest
from dagger import QueryError
from dagger_clients.core import Workspace, core
from dagger_clients.prakteek import prakteek

from com_nyo_prakteek_cicd_common_codeowners import ComNyoPrakteekCicdCommonCodeowners


async def _get_ws() -> Workspace:
    return core().current_workspace()


async def test_managed_files() -> None:
    ws = await _get_ws()
    prakteek_client = prakteek(ws=ws.with_new_file("CODEOWNERS", "* @jesse-we-gotta-cook"))
    rule = prakteek_client.get_rule()
    managed_files = await prakteek_client.get_managed_files(rule=rule)
    assert len(managed_files) == 1
    assert await managed_files[0].name() == "CODEOWNERS"
    assert await managed_files[0].contents() == "* @jesse-we-gotta-cook"


async def test_when_codeowners_file_doesnt_exist() -> None:
    ws = await _get_ws()
    prakteek_client = prakteek(ws=ws)
    rule = prakteek_client.get_rule()
    with pytest.raises(QueryError, match="CODEOWNERS is managed by prakteek and is required to exist"):
        await prakteek_client.get_managed_files(rule=rule)


async def test_when_codeowners_exists_but_is_different_from_expected() -> None:
    ws = (
        (await _get_ws())
        .with_new_file("CODEOWNERS", "* @jesse-we-gotta-cook")
        .with_new_file(
            ".prakteek/prakteek-config.json",
            """
            {
                "maintainers": "science-bitch"
            }
            """,
        )
    )

    codeowners_module = ComNyoPrakteekCicdCommonCodeowners(ws=ws)

    with pytest.raises(ValueError, match="CODEOWNERS content doesn't match expected content*"):
        await codeowners_module.check()
