import json
from pathlib import Path
from textwrap import dedent

from dagger_clients.core import Workspace, core

from com_nyo_prakteek_cicd_common_codeowners import ComNyoPrakteekCicdCommonCodeowners
from com_nyo_prakteek_cicd_common_codeowners.util.defaults import CodeOwnersRuleDefaults


async def test_get_codeowners_config_no_config_file() -> None:
    codeowners_client = _create_codeowners_client(ws=await _get_ws())

    config = await codeowners_client.get_codeowners_config()

    assert config.maintainers == []


async def test_get_codeowners_config() -> None:
    ws = await _ws_with_maintainers_config(maintainers=["science", "bitch"])
    codeowners_client = _create_codeowners_client(ws=ws)

    config = await codeowners_client.get_codeowners_config()

    assert config.maintainers == ["science", "bitch"]


async def test_get_expected_codeowners_content_no_maintainers() -> None:
    codeowners_client = _create_codeowners_client(ws=await _get_ws())

    content = await codeowners_client.get_expected_codeowners_content()

    assert content == f"{CodeOwnersRuleDefaults.DEFAULT_CODEOWNERS_HEADER}\n"


async def test_get_expected_codeowners_content() -> None:
    ws = await _ws_with_maintainers_config(maintainers=["science", "bitch"])
    codeowners_client = _create_codeowners_client(ws=ws)

    content = await codeowners_client.get_expected_codeowners_content()

    assert content == dedent(f"""\
        {CodeOwnersRuleDefaults.DEFAULT_CODEOWNERS_HEADER}
        * @science
        * @bitch
    """)


async def test_fix_no_changes() -> None:
    ws = (await _ws_with_maintainers_config(maintainers=["gus", "fring"])).with_new_file(
        path="CODEOWNERS",
        contents=dedent(f"""\
            {CodeOwnersRuleDefaults.DEFAULT_CODEOWNERS_HEADER}
            * @gus
            * @fring
        """),
    )
    codeowners_client = _create_codeowners_client(ws=ws)

    changes = await codeowners_client.fix()

    assert await changes.filter(include=["CODEOWNERS"]).modified_paths() == []


async def test_fix() -> None:
    ws = await _ws_with_maintainers_config(maintainers=["gus", "fring"])
    codeowners_client = _create_codeowners_client(ws=ws)

    changes = await codeowners_client.fix()
    content = await changes.after().file("CODEOWNERS").contents()

    assert await changes.filter(include=["CODEOWNERS"]).added_paths() == ["CODEOWNERS"]
    assert content == dedent(f"""\
        {CodeOwnersRuleDefaults.DEFAULT_CODEOWNERS_HEADER}
        * @gus
        * @fring
    """)


async def _get_ws() -> Workspace:
    return core().directory().as_workspace()


def _create_codeowners_client(ws: Workspace) -> ComNyoPrakteekCicdCommonCodeowners:
    module_dir = core().host().directory(str(Path(__file__).resolve().parents[1]))
    return ComNyoPrakteekCicdCommonCodeowners.create(ws=ws, module_dir=module_dir)


async def _ws_with_maintainers_config(maintainers: list[str]) -> Workspace:
    return (await _get_ws()).with_new_file(
        ".prakteek/prakteek-config.json",
        json.dumps(
            {
                "com.nyo.prakteek.cicd.common.codeowners": {
                    "maintainers": ", ".join(maintainers),
                }
            }
        ),
    )
