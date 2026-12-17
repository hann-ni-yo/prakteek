from pathlib import Path

from dagger_clients.core import Workspace, core

from dagger_clients.prakteek import prakteek


async def _get_ws() -> Workspace:
    return core().current_workspace()


async def test_managed_files() -> None:
    ws = await _get_ws()
    prakteek_client = prakteek(
        ws=ws.with_new_file("CODEOWNERS", " @jesse-we-gotta-cook")
    )
    rule = prakteek_client.validate_rule()
    managed_files = await prakteek_client.get_managed_files(rule=rule)
    assert len(managed_files) == 1
    assert await managed_files[0].name() == "CODEOWNERS"
