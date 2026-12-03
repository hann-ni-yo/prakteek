from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import PurePosixPath

from dagger import function, object_type
from dagger_clients.core import Container, Directory, Workspace, core

from prakteek.frontmatter_reader import FrontMatterReader


@object_type
@dataclass(kw_only=True)
class Prakteek:
    source: Directory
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
            base_image_address=base_image_address,
        )

    @function
    def container(self) -> Container:
        return core().container().from_(self.base_image_address).with_directory("/src", self.source).with_workdir("/src")

    @function
    async def read_rule(self, directory: str) -> str:
        rule_path = (PurePosixPath(directory) / ".prakteek/prakteek.md").as_posix()
        rule_contents = await self.source.file(rule_path).contents()
        rule = FrontMatterReader().read_content(rule_contents, path=rule_path)
        return json.dumps(asdict(rule))
