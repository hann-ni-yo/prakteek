from dataclasses import dataclass, field
from typing import cast

import frontmatter

from prakteek.util.log import Log

log = Log(__name__)


@dataclass(frozen=True, kw_only=True)
class PrakteekTag:
    name: str
    value: str


@dataclass(frozen=True, kw_only=True)
class PrakteekRuleMetadata:
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, kw_only=True)
class PrakteekRule:
    name: str
    description: str
    tags: list[PrakteekTag] = field(default_factory=list)
    depends_on: list[str] = field(default_factory=list)
    metadata: PrakteekRuleMetadata = field(default_factory=PrakteekRuleMetadata)


@dataclass(frozen=True, kw_only=True)
class FrontMatterReader:
    def read_file(self, path: str) -> PrakteekRule:
        with open(path) as f:
            return self.read_content(f.read(), path=path)

    def read_content(self, content: str, path: str) -> PrakteekRule:
        post = frontmatter.loads(content)
        log.info(f"Reading prakteek rule from {path}")
        return PrakteekRule(
            name=cast(str, post["name"]),
            description=cast(str, post["description"]),
            tags=self._parse_tags(cast(list[str], post["tags"])),
            depends_on=cast(list[str], post.get("depends_on") or []),
            metadata=PrakteekRuleMetadata(metadata={"rule_type": "disk", "rule_path": path}),
        )

    @staticmethod
    def _parse_tags(tags: list[str]) -> list[PrakteekTag]:
        return [PrakteekTag(name=parts[0], value=parts[1]) for tag in tags if (parts := tag.split(":"))]
