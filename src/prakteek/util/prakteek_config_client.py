from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from prakteek import FrontmatterClient
from prakteek.domain.prakteek_rule import PrakteekRule
from prakteek.util.log import Log

log = Log(__name__)


class IgnoredDirectories(StrEnum):
    PYTEST_CACHE = ".pytest_cache"
    VENV = ".venv"


@dataclass(frozen=True, kw_only=True)
class PrakteekConfigClient:
    frontmatter_client: FrontmatterClient

    def get_rule(self, path: Path) -> PrakteekRule:
        log.info(f"Validating {path} for prakteek config")
        self._validate_directory_structure(path=path)
        rule = self.frontmatter_client.read_file(path=str(path / ".prakteek/prakteek.md"))
        self._validate_metadata(rule=rule)
        return rule

    def find_rules(self, path: Path) -> list[PrakteekRule]:
        log.trace(f"Looking for prakteek rules in {path}...")
        rules = []
        for p in path.rglob("*.md"):
            if not p.is_file():
                continue
            if any(part in IgnoredDirectories for part in p.relative_to(path).parts):
                continue
            rules.append(self.frontmatter_client.read_file(path=str(p.resolve())))
        return rules

    @staticmethod
    def _validate_directory_structure(path: Path):
        if not path.is_dir():
            raise NotADirectoryError(f"{path} is not a directory")
        if not Path(path.resolve() / ".prakteek/prakteek.md").is_file():
            raise FileNotFoundError(f"{path} should have a .prakteek/prakteek.md config file")

    @staticmethod
    def _validate_metadata(rule: PrakteekRule) -> None:
        metadata = {item.key: item.value for item in rule.metadata.metadata}
        if metadata.get("rule_type") != "disk":
            raise NotImplementedError("Currently only rules with rule_type=disk are supported")
        elif metadata.get("rule_path") is None:
            raise KeyError("Disk rules need to have a rule_path")
