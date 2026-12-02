from dataclasses import dataclass, field
from typing import cast

import frontmatter

from util.log import Log

log = Log(__name__)


@dataclass(frozen=True, kw_only=True)
class PrakteekTag:
    name: str
    value: str


@dataclass(frozen=True, kw_only=True)
class PrakteekRule:
    name: str
    description: str
    tags: list[PrakteekTag] = field(default_factory=list)
    depends_on: list[str] = field(default_factory=list)


@dataclass(frozen=True, kw_only=True)
class FrontMatterReader:
    def read_file(self, path: str) -> PrakteekRule:
        log.trace(f"Reading prakteek rule from {path}...")
        with open(path) as f:
            post = frontmatter.loads(f.read())
            return PrakteekRule(
                name=cast(str, post["name"]),
                description=cast(str, post["description"]),
                tags=self._parse_tags(cast(list[str], post["tags"])),
                depends_on=cast(list[str], post.get("depends_on") or []),
            )

    @staticmethod
    def _parse_tags(tags: list[str]) -> list[PrakteekTag]:
        return [PrakteekTag(name=parts[0], value=parts[1]) for tag in tags if (parts := tag.split(":"))]
