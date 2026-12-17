from dataclasses import dataclass
from pathlib import Path

from prakteek import FrontmatterClient
from prakteek.domain.prakteek_rule import PrakteekRule
from prakteek.util.log import Log

log = Log(__name__)


@dataclass(frozen=True, kw_only=True)
class PrakteekValidator:
    frontmatter_client: FrontmatterClient

    def validate_rule(self, path: Path) -> PrakteekRule:
        log.info(f"Validating {path} for prakteek config")
        self._validate_directory_structure(path=path)
        rule = self.frontmatter_client.read_file(path=str(path / ".prakteek/prakteek.md"))
        self._validate_metadata(rule=rule)
        self._validate_managed_files_exist(rule=rule)
        return rule

    @staticmethod
    def _validate_directory_structure(path: Path):
        if not path.is_dir():
            raise NotADirectoryError(f"{path} is not a directory")
        if not Path(path.resolve() / ".prakteek/prakteek.md").is_file():
            raise FileNotFoundError(f"{path} should have a .prakteek/prakteek.md config file")

    @staticmethod
    def _validate_metadata(rule: PrakteekRule) -> None:
        if rule.metadata.metadata.get("rule_type") != "disk":
            raise NotImplementedError("Currently only rules with rule_type=disk are supported")
        elif rule.metadata.metadata.get("rule_path") is None:
            raise KeyError("Disk rules need to have a rule_path")

    @staticmethod
    def _validate_managed_files_exist(rule) -> None:
        for file in rule.managed_files:
            if not Path(file).exists():
                raise FileNotFoundError(f"Required file: {file} doesn't exist")
