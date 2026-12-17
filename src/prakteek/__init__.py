from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from dagger import function, object_type
from dagger_clients.core import Directory, ExistsType, File, Workspace

from prakteek.domain.prakteek_rule import PrakteekRule
from prakteek.util.frontmatter_client import FrontmatterClient
from prakteek.util.log import Log
from prakteek.util.prakteek_validator import PrakteekValidator

log = Log(__name__)


@object_type
@dataclass(kw_only=True)
class Prakteek:
    source: Directory
    workspace: Workspace
    base_image_address: str

    @classmethod
    def create(
        cls,
        ws: Workspace,
        base_image_address: str = "python:3.15.2",
    ) -> Prakteek:
        return cls(
            source=ws.directory(
                "/",
                exclude=[
                    "**/.dagger",
                    "**/.git",
                ],
                gitignore=True,
            ),
            workspace=ws,
            base_image_address=base_image_address,
        )

    @function
    async def validate_rule(self, directory: Directory | None = None) -> PrakteekRule:
        validator = PrakteekValidator(frontmatter_client=FrontmatterClient())
        with TemporaryDirectory() as temporary_directory:
            await (directory or self.workspace.directory(".")).export(temporary_directory)
            return validator.validate_rule(path=Path(temporary_directory))

    @function
    async def required_file_exists(self, file_path: str) -> File | None:
        if not await self.workspace.directory(".").exists(path=file_path, expected_type=ExistsType.REGULAR_TYPE):
            raise FileNotFoundError(f"{file_path} is required to exist")
        return self.workspace.file(path=file_path)

    @function
    async def get_managed_files(self, rule: PrakteekRule) -> list[File]:
        files = []
        for file_path in rule.managed_files:
            files.append(await self.workspace.file(path=file_path))
        return files
