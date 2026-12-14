from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import cast

import frontmatter
from frontmatter import Post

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
class FrontmatterClient:
    @staticmethod
    def write_rule(rule_dir: str, rule: PrakteekRule) -> None:
        log.info(f"Writing rule: {rule} to {rule_dir}")
        rule_path = Path(rule_dir, ".prakteek/prakteek.md")
        rule_path.parent.mkdir(parents=True, exist_ok=True)
        post = FrontmatterClient._create_post(rule)
        with rule_path.open("w") as rule_config_file:
            frontmatter.dump(post=post, fd=rule_config_file)

    @staticmethod
    def _create_post(rule: PrakteekRule) -> Post:
        post = frontmatter.Post("", **asdict(rule))
        post["tags"] = [f"{tag.name}:{tag.value}" for tag in rule.tags]
        post["metadata"] = {} if not rule.metadata else rule.metadata.metadata
        return post

    def read_file(self, path: str) -> PrakteekRule:
        with open(path) as f:
            return self.read_content(f.read(), path=path)

    def read_content(self, content: str, path: str) -> PrakteekRule:
        log.info(f"Reading prakteek rule from {path}")
        post = frontmatter.loads(content)
        return PrakteekRule(
            name=cast(str, post["name"]),
            description=cast(str, post["description"]),
            tags=self._parse_tags(cast(list[str], post["tags"])),
            depends_on=cast(list[str], post.get("depends_on") or []),
            metadata=self._parse_or_create_metadata(
                metadata=cast(dict[str, str], post.metadata.get("metadata") or {}),
                path=path,
            ),
        )

    @staticmethod
    def _parse_tags(tags: list[str]) -> list[PrakteekTag]:
        return [PrakteekTag(name=parts[0], value=parts[1]) for tag in tags if (parts := tag.split(":"))]

    @staticmethod
    def _parse_or_create_metadata(metadata: dict[str, str], path: str) -> PrakteekRuleMetadata:
        if not metadata:
            return PrakteekRuleMetadata(metadata={"rule_type": "disk", "rule_path": path})
        else:
            return PrakteekRuleMetadata(metadata=metadata)
