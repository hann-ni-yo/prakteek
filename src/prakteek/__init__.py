from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import cast

from dagger import QueryError, function, object_type
from dagger_clients.core import Directory, ExistsType, File, Workspace

from prakteek.domain.prakteek_config import PrakteekConfig, PrakteekConfigKeyValue
from prakteek.domain.prakteek_rule import PrakteekRule
from prakteek.util.defaults import PrakteekDefaults
from prakteek.util.frontmatter_client import FrontmatterClient
from prakteek.util.log import Log
from prakteek.util.prakteek_config_client import PrakteekConfigClient

log = Log(__name__)


@object_type
@dataclass(kw_only=True)
class Prakteek:
    source: Directory
    workspace: Workspace
    base_image_address: str

    @classmethod
    def create(cls, ws: Workspace, base_image_address: str = "python:3.15.2") -> Prakteek:
        return cls(
            source=ws.directory("/", exclude=["**/.dagger", "**/.git"], gitignore=True),
            workspace=ws,
            base_image_address=base_image_address,
        )

    @function
    async def get_rule(self, directory: Directory | None = None) -> PrakteekRule:
        with TemporaryDirectory() as temporary_directory:
            await (directory or self.workspace.directory(".")).export(temporary_directory)
            return PrakteekConfigClient(
                frontmatter_client=FrontmatterClient(
                    rule_location=self.get_prakteek_rule_location(),
                )
            ).get_rule(path=Path(temporary_directory))

    @function
    async def get_managed_files(self, rule: PrakteekRule) -> list[File]:
        files = []
        for file_path in rule.managed_files:
            if not await self.workspace.directory(".").exists(path=file_path, expected_type=ExistsType.REGULAR_TYPE):
                raise FileNotFoundError(f"{file_path} is managed by prakteek and is required to exist")
            files.append(await self.workspace.file(path=file_path))
        return files

    @function
    async def get_prakteek_rule_config(self, rule: PrakteekRule) -> PrakteekConfig:
        raw_config = await self._get_raw_config()
        raw_config_for_rule = cast(dict[str, str], raw_config.get(rule.name, {}))
        return self._parse_raw_config(raw_config=raw_config_for_rule)

    @function
    def get_prakteek_rule_location(self) -> str:
        return PrakteekDefaults.DEFAULT_PRAKTEEK_RULE_LOCATION

    @function
    def get_prakteek_config_location(self) -> str:
        return PrakteekDefaults.DEFAULT_PRAKTEEK_CONFIG_LOCATION

    @staticmethod
    def _parse_raw_config(raw_config: dict[str, str]) -> PrakteekConfig:
        config = []
        for key_value_pair in list(raw_config.items()):
            config.append(PrakteekConfigKeyValue(key=key_value_pair[0], value=key_value_pair[1]))
        return PrakteekConfig(vals=config)

    async def _get_raw_config(self) -> dict[str, str]:
        try:
            content = await self.workspace.file(self.get_prakteek_config_location()).contents()
            return json.loads(content)
        except QueryError:
            return {}
