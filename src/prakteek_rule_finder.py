from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from frontmatter_reader import FrontMatterReader, PrakteekRule
from util.log import Log

log = Log(__name__)


class PrakteekRuleFinder(Protocol):
    def find_prakteek_rules(self, location: str) -> list[PrakteekRule]: ...


@dataclass(frozen=True, kw_only=True)
class PrakteekRuleDiskFinder:
    frontmatter_reader: FrontMatterReader

    def find_prakteek_rules(self, location: str) -> list[PrakteekRule]:
        log.trace(f"Looking for prakteek rules in {location}...")
        md_files = [p for p in Path(location).rglob("*.md") if p.is_file()]
        rules = []
        for md_file in md_files:
            rules.append(self.frontmatter_reader.read_file(path=str(md_file.resolve())))
        return rules
