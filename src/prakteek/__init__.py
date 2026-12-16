from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from dagger import function, object_type
from dagger_clients.core import Container, Directory, Workspace, core

from prakteek.util.frontmatter_client import FrontmatterClient
from prakteek.util.log import Log
from prakteek.util.prakteek_validator import PrakteekValidator

log = Log(__name__)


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
    async def validate_rule(self, directory: str) -> str:
        validator = PrakteekValidator(frontmatter_client=FrontmatterClient())
        entries = await self.source.entries()
        log.info(f"entries: {entries}")
        rule = validator.validate(path=Path(directory.lstrip("/")))
        return json.dumps(asdict(rule))
