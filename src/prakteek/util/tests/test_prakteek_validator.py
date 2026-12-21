import tempfile
from pathlib import Path

import pytest

from prakteek import FrontmatterClient
from prakteek.domain.prakteek_rule import PrakteekMetadataKeyValue, PrakteekRule, PrakteekRuleMetadata, PrakteekTag
from prakteek.util.prakteek_config_client import PrakteekConfigClient


@pytest.fixture
def practices_dir() -> Path:
    return Path(__file__).resolve().parents[4] / "practices"


@pytest.fixture
def frontmatter_client() -> FrontmatterClient:
    return FrontmatterClient()


@pytest.fixture
def prakteek_validator(frontmatter_client: FrontmatterClient) -> PrakteekConfigClient:
    return PrakteekConfigClient(frontmatter_client=frontmatter_client)


def test_validate_when_no_config_on_path(prakteek_validator: PrakteekConfigClient) -> None:
    path = Path(tempfile.mkdtemp())
    with pytest.raises(FileNotFoundError, match=f"{path} should have a .prakteek/prakteek.md config file"):
        prakteek_validator.get_rule(path=path)


def test_validate_with_specified_metadata(prakteek_validator: PrakteekConfigClient, frontmatter_client: FrontmatterClient) -> None:
    path = Path(tempfile.mkdtemp())
    rule = PrakteekRule(
        name="name",
        description="description",
        tags=[
            PrakteekTag(name="tagName1", value="tagValue1"),
            PrakteekTag(name="tagName2", value="tagValue2"),
        ],
        metadata=PrakteekRuleMetadata(
            metadata=[
                PrakteekMetadataKeyValue(key="rule_path", value=str(path / ".prakteek/prakteek.md")),
                PrakteekMetadataKeyValue(key="rule_type", value="disk"),
            ]
        ),
    )
    frontmatter_client.write_rule(rule_dir=str(path), rule=rule)

    parsed_rule = prakteek_validator.get_rule(path=path)

    assert parsed_rule == rule


def test_validate(prakteek_validator: PrakteekConfigClient, frontmatter_client: FrontmatterClient) -> None:
    path = Path(tempfile.mkdtemp())
    rule = PrakteekRule(
        name="name",
        description="description",
        tags=[
            PrakteekTag(name="tagName1", value="tagValue1"),
            PrakteekTag(name="tagName2", value="tagValue2"),
        ],
    )
    frontmatter_client.write_rule(rule_dir=str(path), rule=rule)

    parsed_rule = prakteek_validator.get_rule(path=path)

    assert parsed_rule.name == rule.name
    assert parsed_rule.description == rule.description
    assert parsed_rule.tags == rule.tags

    assert parsed_rule.metadata == PrakteekRuleMetadata(
        metadata=[
            PrakteekMetadataKeyValue(key="rule_type", value="disk"),
            PrakteekMetadataKeyValue(key="rule_path", value=str(path / ".prakteek/prakteek.md")),
        ]
    )


def test_find_prakteek_rules(prakteek_validator: PrakteekConfigClient, practices_dir: Path) -> None:
    prakteek_rules = prakteek_validator.find_rules(path=practices_dir)
    assert len(prakteek_rules) == 8


def test_find_prakteek_rules_ignores_virtual_environments(prakteek_validator: PrakteekConfigClient, tmp_path: Path) -> None:
    venv_path = tmp_path / ".venv" / "lib"
    venv_path.mkdir(parents=True)
    (venv_path / "metadata.md").write_text("not a practice")

    assert prakteek_validator.find_rules(path=tmp_path) == []


def test_find_prakteek_rules_ignores_pytest_cache(prakteek_validator: PrakteekConfigClient, tmp_path: Path) -> None:
    cache_path = tmp_path / ".pytest_cache"
    cache_path.mkdir()
    (cache_path / "README.md").write_text("not a practice")

    assert prakteek_validator.find_rules(path=tmp_path) == []
