import tempfile
from pathlib import Path

import pytest

from prakteek import FrontmatterClient
from prakteek.domain.prakteek_rule import PrakteekRule, PrakteekRuleMetadata, PrakteekTag
from prakteek.util.prakteek_validator import PrakteekValidator


@pytest.fixture
def frontmatter_client() -> FrontmatterClient:
    return FrontmatterClient()


@pytest.fixture
def prakteek_validator(frontmatter_client: FrontmatterClient) -> PrakteekValidator:
    return PrakteekValidator(frontmatter_client=frontmatter_client)


def test_validate_when_no_config_on_path(prakteek_validator: PrakteekValidator) -> None:
    path = Path(tempfile.mkdtemp())
    with pytest.raises(FileNotFoundError, match=f"{path} should have a .prakteek/prakteek.md config file"):
        prakteek_validator.validate_rule(path=path)


def test_validate_with_specified_metadata(prakteek_validator: PrakteekValidator, frontmatter_client: FrontmatterClient) -> None:
    path = Path(tempfile.mkdtemp())
    rule = PrakteekRule(
        name="name",
        description="description",
        tags=[
            PrakteekTag(name="tagName1", value="tagValue1"),
            PrakteekTag(name="tagName2", value="tagValue2"),
        ],
        metadata=PrakteekRuleMetadata(
            metadata={
                "rule_path": str(path / ".prakteek/prakteek.md"),
                "rule_type": "disk",
            }
        ),
    )
    frontmatter_client.write_rule(rule_dir=str(path), rule=rule)

    parsed_rule = prakteek_validator.validate_rule(path=path)

    assert parsed_rule == rule


def test_validate(prakteek_validator: PrakteekValidator, frontmatter_client: FrontmatterClient) -> None:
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

    parsed_rule = prakteek_validator.validate_rule(path=path)

    assert parsed_rule.name == rule.name
    assert parsed_rule.description == rule.description
    assert parsed_rule.tags == rule.tags

    assert parsed_rule.metadata == PrakteekRuleMetadata(
        metadata={
            "rule_path": str(path / ".prakteek/prakteek.md"),
            "rule_type": "disk",
        }
    )
