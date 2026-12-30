import json
from pathlib import Path

import pytest
from dagger_clients.core import Container, core

from com_nyo_prakteek_cicd_common_license import ComNyoPrakteekCicdCommonLicense
from com_nyo_prakteek_cicd_common_license.util.defaults import AvailableLicenses


class Defaults:
    IMAGE = "ghcr.io/astral-sh/uv:python3.15-trixie"
    WORKSPACE_DIR = "/repo"


async def test_get_license_config_license_no_config_file_defaults_to_mit() -> None:
    license_client = _create_license_client(container=await _get_initial_container())

    config = await license_client.get_config()

    assert config.license == "mit"


async def test_get_license_config_license_provided() -> None:
    license_client = _create_license_client(
        container=await _get_container_with_config(
            container=None,
            license_str="gpl",
            license_holder=None,
            license_year=None,
        )
    )

    config = await license_client.get_config()

    assert config.license == "gpl"


async def test_get_license_config_license_invalid_license_str() -> None:
    license_client = _create_license_client(
        container=await _get_container_with_config(
            container=None,
            license_str="meow",
            license_holder=None,
            license_year=None,
        )
    )

    with pytest.raises(ValueError, match=f"Configured meow is not valid, supported licenses are: {', '.join(l.value for l in AvailableLicenses)}"):
        await license_client.get_config()


async def test_get_license_config_license_holder_no_config_file_and_no_git_defaults_to_empty_str() -> None:
    license_client = _create_license_client(container=await _get_initial_container())

    config = await license_client.get_config()

    assert config.license_holder == ""


async def test_get_license_config_license_holder() -> None:
    license_client = _create_license_client(
        container=await _get_container_with_config(
            container=None,
            license_str=None,
            license_holder="walt.whitman@albuquerque.nm",
            license_year=None,
        )
    )

    config = await license_client.get_config()

    assert config.license_holder == "walt.whitman@albuquerque.nm"


async def test_get_license_config_license_holder_git_defaults_to_git_user_when_no_config() -> None:
    license_client = _create_license_client(
        container=await _get_container_with_git_repo(
            git_username="wblanco",
            git_email="walter-blanco@nuevomexico.com",
        )
    )

    config = await license_client.get_config()

    assert config.license_holder == "wblanco"


async def test_get_license_config_license_holder_config_overrides_git_user() -> None:
    git_repo_container = await _get_container_with_git_repo(
        git_username="wblanco",
        git_email="walter-blanco@nuevomexico.com",
    )
    license_client = _create_license_client(
        container=await _get_container_with_config(
            container=git_repo_container,
            license_str=None,
            license_holder="wwhite@madrigal.com",
            license_year=None,
        )
    )

    config = await license_client.get_config()

    assert config.license_holder == "wwhite@madrigal.com"


async def test_get_license_config_license_year_no_config_file_defaults_to_2026() -> None:
    license_client = _create_license_client(container=await _get_initial_container())

    config = await license_client.get_config()

    assert config.license_year == "2026"


async def test_get_license_config_license_year() -> None:
    license_client = _create_license_client(
        container=await _get_container_with_config(
            container=None,
            license_str=None,
            license_holder=None,
            license_year="2027",
        )
    )

    config = await license_client.get_config()

    assert config.license_year == "2027"


async def _get_initial_container() -> Container:
    return await core().container().from_(Defaults.IMAGE).with_workdir(Defaults.WORKSPACE_DIR)


async def _get_container_with_git_repo(git_username: str, git_email: str) -> Container:
    container = await _get_initial_container()
    return (
        container.with_exec(["git", "init", "-b", "main"])
        .with_exec(["git", "config", "user.name", git_username])
        .with_exec(["git", "config", "user.email", git_email])
        .with_new_file("initial-file", "")
        .with_exec(["git", "add", "."])
        .with_exec(["git", "commit", "-m", "initial commit"])
    )


async def _get_container_with_config(
    container: Container | None,
    license_str: str | None,
    license_holder: str | None,
    license_year: str | None,
) -> Container:
    return (container if container is not None else await _get_initial_container()).with_new_file(
        ".prakteek/prakteek-config.json",
        json.dumps(
            {
                "com.nyo.prakteek.cicd.common.license": {
                    **({"license": license_str} if license_str else {}),
                    **({"license_holder": license_holder} if license_holder else {}),
                    **({"license_year": license_year} if license_year else {}),
                }
            }
        ),
    )


def _create_license_client(container: Container) -> ComNyoPrakteekCicdCommonLicense:
    ws = container.directory(Defaults.WORKSPACE_DIR).as_workspace()
    module_dir = core().host().directory(str(Path(__file__).resolve().parents[1]))
    return ComNyoPrakteekCicdCommonLicense.create(ws=ws, module_dir=module_dir)
