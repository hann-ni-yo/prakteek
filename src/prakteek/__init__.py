from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from dagger import function, object_type
from dagger_clients.core import Directory, ExistsType, File, Workspace

from prakteek.domain.prakteek_rule import PrakteekRule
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
            return PrakteekConfigClient(frontmatter_client=FrontmatterClient()).get_rule(path=Path(temporary_directory))

    @function
    async def get_managed_files(self, rule: PrakteekRule) -> list[File]:
        files = []
        for file_path in rule.managed_files:
            if not await self.workspace.directory(".").exists(path=file_path, expected_type=ExistsType.REGULAR_TYPE):
                raise FileNotFoundError(f"{file_path} is managed by prakteek and is required to exist")
            files.append(await self.workspace.file(path=file_path))
        return files
