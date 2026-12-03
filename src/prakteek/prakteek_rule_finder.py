from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Protocol

from prakteek.frontmatter_reader import FrontMatterReader, PrakteekRule
from prakteek.util.log import Log

log = Log(__name__)


class PrakteekRuleFinder(Protocol):
    def find_prakteek_rules(self, location: str) -> list[PrakteekRule]: ...


class IgnoredDirectories(StrEnum):
    PYTEST_CACHE = ".pytest_cache"
    VENV = ".venv"


@dataclass(frozen=True, kw_only=True)
class PrakteekRuleDiskFinder:
    frontmatter_reader: FrontMatterReader

    def find_prakteek_rules(self, location: str) -> list[PrakteekRule]:
        log.trace(f"Looking for prakteek rules in {location}...")
        root = Path(location)
        rules = []
        for p in root.rglob("*.md"):
            if not p.is_file():
                continue
            if any(part in IgnoredDirectories for part in p.relative_to(root).parts):
                continue
            rules.append(self.frontmatter_reader.read_file(path=str(p.resolve())))
        return rules
