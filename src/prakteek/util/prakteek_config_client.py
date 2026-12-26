import json
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import cast

from dagger import QueryError
from dagger_clients.core import ExistsType, File, Workspace

from prakteek import FrontmatterClient, PrakteekDefaults
from prakteek.domain.prakteek_config import PrakteekConfig, PrakteekConfigKeyValue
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
    async def get_managed_files(workspace: Workspace, rule: PrakteekRule) -> list[File]:
        files = []
        for file_path in rule.managed_files:
            if not await workspace.directory(".").exists(path=file_path, expected_type=ExistsType.REGULAR_TYPE):
                raise FileNotFoundError(f"{file_path} is managed by prakteek and is required to exist")
            files.append(await workspace.file(path=file_path))
        return files

    @staticmethod
    def get_prakteek_rule_location() -> str:
        return PrakteekDefaults.DEFAULT_PRAKTEEK_RULE_LOCATION

    @staticmethod
    def get_prakteek_config_location() -> str:
        return PrakteekDefaults.DEFAULT_PRAKTEEK_CONFIG_LOCATION

    async def get_prakteek_rule_config(self, workspace: Workspace, rule: PrakteekRule) -> PrakteekConfig:
        raw_config = await self._get_raw_config(workspace=workspace)
        raw_config_for_rule = cast(dict[str, str], raw_config.get(rule.name, {}))
        return self._parse_raw_config(raw_config=raw_config_for_rule)

    @staticmethod
    def _parse_raw_config(raw_config: dict[str, str]) -> PrakteekConfig:
        config = []
        for key_value_pair in list(raw_config.items()):
            config.append(PrakteekConfigKeyValue(key=key_value_pair[0], value=key_value_pair[1]))
        return PrakteekConfig(vals=config)

    async def _get_raw_config(self, workspace: Workspace) -> dict[str, str]:
        try:
            content = await workspace.file(self.get_prakteek_config_location()).contents()
            return json.loads(content)
        except QueryError:
            return {}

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
