from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from dagger import check, function, object_type
from dagger_clients.core import Changeset, Directory, File, Workspace, core
from dagger_clients.prakteek import PrakteekConfigKeyValue, PrakteekRule, prakteek

from com_nyo_prakteek_cicd_common_codeowners.domain.codeowners_config import CodeownersConfig
from com_nyo_prakteek_cicd_common_codeowners.util.defaults import CodeOwnersRuleDefaults


@object_type
@dataclass(kw_only=True)
class ComNyoPrakteekCicdCommonCodeowners:
    ws: Workspace
    module_dir: Directory

    @classmethod
    def create(cls, ws: Workspace) -> ComNyoPrakteekCicdCommonCodeowners:
        return cls(
            ws=ws,
            module_dir=cls._get_module_dir(),
        )

    @function
    @check
    async def check(self) -> None:
        codeowners_file = await self._get_codeowners_file()
        current_content = await codeowners_file.contents()
        expected_content = await self.get_expected_codeowners_content()

        if current_content != expected_content:
            raise ValueError(f"CODEOWNERS content doesn't match expected content, should be: \n{expected_content}")

    @function
    async def fix(self) -> Changeset:
        expected_content = await self.get_expected_codeowners_content()
        return self.ws.with_new_file("CODEOWNERS", expected_content).changes()

    @function
    async def get_codeowners_config(self) -> CodeownersConfig:
        rule = await self._get_rule()
        config = prakteek(ws=self.ws).get_prakteek_rule_config(rule=rule)
        raw_config_values = await config.vals()
        return CodeownersConfig(maintainers=await self._parse_maintainers(raw_config_values))

    @function
    async def get_expected_codeowners_content(self) -> str:
        config = await self.get_codeowners_config()
        maintainers = config.maintainers

        lines = [
            f"{CodeOwnersRuleDefaults.DEFAULT_CODEOWNERS_HEADER}",
            *(f"* @{m.lstrip('@')}" for m in maintainers),
        ]

        return "\n".join(lines) + "\n"

    async def _get_rule(self) -> PrakteekRule:
        prakteek_client = prakteek(ws=self.module_dir.as_workspace())
        return prakteek_client.get_rule()

    async def _get_codeowners_file(self) -> File:
        rule = await self._get_rule()
        files = await prakteek(ws=self.ws).get_managed_files(rule=rule)
        return files[0]

    @staticmethod
    def _get_module_dir() -> Directory:
        module_path = f"{Path(__file__).resolve().parents[2]}/.prakteek"
        host_dir = core().host().directory(module_path)
        module_dir = core().directory().with_directory(".prakteek/", host_dir)
        return module_dir

    @staticmethod
    async def _parse_maintainers(vals: list[PrakteekConfigKeyValue]) -> list[str]:
        if not vals:
            return []
        maintainers = []
        for val in vals:
            if await val.key() == "maintainers":
                maintainers.extend((await val.value()).replace(" ", "").split(","))
        return maintainers
