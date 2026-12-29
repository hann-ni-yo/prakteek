from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from dagger import check, function, object_type
from dagger_clients.core import Directory, File, Workspace, core
from dagger_clients.prakteek import PrakteekConfigKeyValue, PrakteekRule, prakteek

from com_nyo_prakteek_cicd_common_license.domain.license_config import LicenseConfig
from com_nyo_prakteek_cicd_common_license.util.defaults import AvailableLicenses, LicenseDefaults


@object_type
@dataclass(kw_only=True)
class ComNyoPrakteekCicdCommonLicense:
    ws: Workspace
    module_dir: Directory

    @classmethod
    def create(cls, ws: Workspace) -> ComNyoPrakteekCicdCommonLicense:
        return cls(
            ws=ws,
            module_dir=cls._get_module_dir(),
        )

    @function
    async def get_license_config(self) -> LicenseConfig:
        rule = await self._get_rule()
        config = prakteek(ws=self.ws).get_prakteek_rule_config(rule=rule)
        return LicenseConfig(
            license=await self._parse_license(vals=await config.vals()),
        )

    @check
    @function
    def check(self) -> None:
        return

    @staticmethod
    def _get_module_dir() -> Directory:
        module_path = f"{Path(__file__).resolve().parents[2]}/.prakteek"
        host_dir = core().host().directory(module_path)
        module_dir = core().directory().with_directory(".prakteek/", host_dir)
        return module_dir

    @staticmethod
    async def _parse_license(vals: list[PrakteekConfigKeyValue]) -> str:
        if not vals:
            return LicenseDefaults.DEFAULT_LICENSE

        for val in vals:
            if await val.key() == "licence_value":
                licence_value = await val.value()
                if not licence_value in AvailableLicenses:
                    raise ValueError(f"Invalid {licence_value} license type, supported are: {', '.join(l.value for l in AvailableLicenses)}.")
        return LicenseDefaults.DEFAULT_LICENSE

    async def _get_rule(self) -> PrakteekRule:
        prakteek_client = prakteek(ws=self.module_dir.as_workspace())
        return prakteek_client.get_rule()

    async def _get_license_file(self) -> File:
        rule = await self._get_rule()
        files = await prakteek(ws=self.ws).get_managed_files(rule=rule)
        return files[0]
