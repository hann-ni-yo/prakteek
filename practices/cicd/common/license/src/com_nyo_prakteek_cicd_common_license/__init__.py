from __future__ import annotations

from dataclasses import dataclass

from dagger import QueryError, check, function, object_type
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
    def create(
        cls,
        ws: Workspace,
        module_dir: Directory | None = None,
    ) -> ComNyoPrakteekCicdCommonLicense:
        return cls(
            ws=ws,
            module_dir=module_dir if module_dir is not None else cls._get_module_dir(),
        )

    @function
    async def get_config(self) -> LicenseConfig:
        rule = await self._get_rule()
        config = prakteek(ws=self.ws).get_prakteek_rule_config(rule=rule)
        return await self._parse_license(vals=await config.vals())

    @check
    @function
    def check(self) -> None:
        return

    @staticmethod
    def _get_module_dir() -> Directory:
        return core().current_module().source()

    async def _parse_license(self, vals: list[PrakteekConfigKeyValue]) -> LicenseConfig:
        vals_as_dict = await self._to_dict(vals)
        return LicenseConfig(
            license=self._parse_license_str(vals_as_dict=vals_as_dict),
            license_holder=vals_as_dict.get("license_holder", await self._attempt_to_determine_git_user()),
            license_year=vals_as_dict.get("license_year", LicenseDefaults.DEFAULT_LICENSE_YEAR),
        )

    @staticmethod
    def _parse_license_str(vals_as_dict: dict[str, str]) -> str:
        raw_license = vals_as_dict.get("license", LicenseDefaults.DEFAULT_LICENSE)
        if raw_license not in AvailableLicenses:
            raise ValueError(f"Configured {raw_license} is not valid, supported licenses are: {', '.join(l.value for l in AvailableLicenses)}")
        return raw_license

    async def _attempt_to_determine_git_user(self) -> str:
        try:
            return await self.ws.git().head().target_commit().author_name()
        except QueryError:
            return ""

    @staticmethod
    async def _to_dict(vals: list[PrakteekConfigKeyValue]) -> dict[str, str]:
        if not vals:
            return {}
        vals_as_dict = {}
        for val in vals:
            vals_as_dict[await val.key()] = await val.value()
        return vals_as_dict

    async def _get_rule(self) -> PrakteekRule:
        prakteek_client = prakteek(ws=self.module_dir.as_workspace())
        return prakteek_client.get_rule()

    async def _get_license_file(self) -> File:
        rule = await self._get_rule()
        files = await prakteek(ws=self.ws).get_managed_files(rule=rule)
        return files[0]
