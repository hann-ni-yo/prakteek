from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from dagger import function, object_type
from dagger_clients.core import Directory, File, Workspace

from prakteek.domain.prakteek_config import PrakteekConfig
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
    prakteek_config_client: PrakteekConfigClient
    base_image_address: str

    @classmethod
    def create(cls, ws: Workspace, base_image_address: str = "python:3.15.2") -> Prakteek:
        return cls(
            source=ws.directory("/", exclude=["**/.dagger", "**/.git"], gitignore=True),
            workspace=ws,
            base_image_address=base_image_address,
            prakteek_config_client=PrakteekConfigClient(
                frontmatter_client=FrontmatterClient(rule_location=PrakteekDefaults.DEFAULT_PRAKTEEK_RULE_LOCATION),
            ),
        )

    @function
    async def get_rule(self, directory: Directory | None = None) -> PrakteekRule:
        with TemporaryDirectory() as temporary_directory:
            await (directory or self.workspace.directory(".")).export(temporary_directory)
            return self.prakteek_config_client.get_rule(path=Path(temporary_directory))

    @function
    async def get_managed_files(self, rule: PrakteekRule) -> list[File]:
        return await self.prakteek_config_client.get_managed_files(workspace=self.workspace, rule=rule)

    @function
    async def get_prakteek_rule_config(self, rule: PrakteekRule) -> PrakteekConfig:
        return await self.prakteek_config_client.get_prakteek_rule_config(workspace=self.workspace, rule=rule)

    @function
    def get_prakteek_rule_location(self) -> str:
        return self.prakteek_config_client.get_prakteek_rule_location()

    @function
    def get_prakteek_config_location(self) -> str:
        return self.prakteek_config_client.get_prakteek_config_location()
