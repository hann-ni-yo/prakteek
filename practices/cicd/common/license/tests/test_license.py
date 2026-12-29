import json

from dagger_clients.core import Workspace, core

from com_nyo_prakteek_cicd_common_license import ComNyoPrakteekCicdCommonLicense


async def test_get_license_config_no_config_file_defaults_to_mit() -> None:
    license_client = ComNyoPrakteekCicdCommonLicense.create(ws=await _get_ws())

    config = await license_client.get_license_config()

    assert config.license == "mit"


async def _get_ws() -> Workspace:
    return core().directory().as_workspace()


async def _ws_with_maintainers_config(license_str: str) -> Workspace:
    return (await _get_ws()).with_new_file(
        ".prakteek/prakteek-config.json",
        json.dumps(
            {
                "com.nyo.prakteek.cicd.common.license": {
                    "license": f"{license_str}",
                }
            }
        ),
    )
