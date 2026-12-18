from __future__ import annotations

import json
from dataclasses import dataclass

from dagger import QueryError, check, function, object_type
from dagger_clients.core import File, Workspace
from dagger_clients.prakteek import PrakteekRule, prakteek

from com_nyo_prakteek_cicd_common_codeowners.domain.codeowners_config import (
    CodeownersConfig,
)


@object_type
@dataclass(kw_only=True)
class ComNyoPrakteekCicdCommonCodeowners:
    ws: Workspace

    @classmethod
    def create(cls, ws: Workspace) -> ComNyoPrakteekCicdCommonCodeowners:
        return cls(ws=ws)

    @function
    @check
    async def check(self) -> None:
        codeowners_file = await self._get_codeowners_file()
        current_content = await codeowners_file.contents()
        expected_content = await self.get_expected_codeowners_content()

        if current_content != expected_content:
            raise ValueError(f"CODEOWNERS content doesn't match expected content, should be: \n{expected_content}")

    @function
    async def get_codeowners_config(self) -> CodeownersConfig:
        config = await self._get_prakteek_config()
        if not config.get("maintainers"):
            return CodeownersConfig(maintainers=[])
        return CodeownersConfig(maintainers=str(config.get("maintainers")).split(","))

    @function
    async def get_expected_codeowners_content(self) -> str:
        config = await self.get_codeowners_config()
        maintainers = config.maintainers

        lines = [
            "# This file is managed by a prakteek rule.",
            *(f"* @{m.lstrip('@')}" for m in maintainers),
        ]

        return "\n".join(lines)

    # TODO: put in standard prakteek module
    async def _get_prakteek_config(self) -> dict[str, str]:
        try:
            content = await self.ws.file(self._get_prakteek_config_location()).contents()
        except QueryError:
            return {}
        return json.loads(content)

    # TODO: put in standard prakteek module
    def _get_prakteek_config_location(self) -> str:
        return ".prakteek/prakteek-config.json"

    # TODO: don't recreate client each time
    async def _get_rule(self) -> PrakteekRule:
        prakteek_client = prakteek(ws=self.ws)
        return prakteek_client.get_rule(directory=self.ws.directory("."))

    async def _get_codeowners_file(self) -> File:
        rule = await self._get_rule()
        files = await prakteek(ws=self.ws).get_managed_files(rule=rule)
        return files[0]
