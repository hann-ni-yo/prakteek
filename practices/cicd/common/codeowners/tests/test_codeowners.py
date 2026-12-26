import json
from textwrap import dedent

from dagger_clients.core import Workspace, core

from com_nyo_prakteek_cicd_common_codeowners import ComNyoPrakteekCicdCommonCodeowners
from com_nyo_prakteek_cicd_common_codeowners.util.defaults import CodeOwnersRuleDefaults


async def test_get_codeowners_config_no_config_file() -> None:
    codeowners_client = ComNyoPrakteekCicdCommonCodeowners.create(ws=await _get_ws())

    config = await codeowners_client.get_codeowners_config()

    assert config.maintainers == []


async def test_get_codeowners_config() -> None:
    ws = await _ws_with_maintainers_config(maintainers=["science", "bitch"])
    codeowners_client = ComNyoPrakteekCicdCommonCodeowners.create(ws=ws)

    config = await codeowners_client.get_codeowners_config()

    assert config.maintainers == ["science", "bitch"]


async def test_get_expected_codeowners_content_no_maintainers() -> None:
    codeowners_client = ComNyoPrakteekCicdCommonCodeowners.create(ws=await _get_ws())

    content = await codeowners_client.get_expected_codeowners_content()

    assert content == f"{CodeOwnersRuleDefaults.DEFAULT_CODEOWNERS_HEADER}\n"


async def test_get_expected_codeowners_content_() -> None:
    ws = await _ws_with_maintainers_config(maintainers=["science", "bitch"])
    codeowners_client = ComNyoPrakteekCicdCommonCodeowners.create(ws=ws)

    content = await codeowners_client.get_expected_codeowners_content()

    assert content == dedent(f"""\
        {CodeOwnersRuleDefaults.DEFAULT_CODEOWNERS_HEADER}
        * @science
        * @bitch
    """)


async def _get_ws() -> Workspace:
    return core().current_workspace()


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
