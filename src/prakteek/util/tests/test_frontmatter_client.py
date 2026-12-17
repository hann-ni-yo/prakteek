from pathlib import Path

import pytest

from prakteek import FrontmatterClient
from prakteek.domain.prakteek_rule import PrakteekTag


@pytest.fixture
def practices_dir() -> str:
    return str(Path(__file__).resolve().parents[4] / "practices")


@pytest.fixture
def frontmatter_client() -> FrontmatterClient:
    return FrontmatterClient()


def test_name(frontmatter_client: FrontmatterClient, practices_dir: str) -> None:
    prakteek_rule = frontmatter_client.read_file(path=f"{practices_dir}/cicd/github/actions-lockfile/.prakteek/prakteek.md")

    assert prakteek_rule.name == "com.nyo.prakteek.cicd.github.actions-lockfile"


def test_description(frontmatter_client: FrontmatterClient, practices_dir: str) -> None:
    prakteek_rule = frontmatter_client.read_file(path=f"{practices_dir}/cicd/github/actions-lockfile/.prakteek/prakteek.md")

    assert prakteek_rule.description == "Github actions should have a lock file"


def test_tags(frontmatter_client: FrontmatterClient, practices_dir: str) -> None:
    prakteek_rule = frontmatter_client.read_file(path=f"{practices_dir}/cicd/github/actions-lockfile/.prakteek/prakteek.md")
    tags = prakteek_rule.tags

    assert len(tags) == 4
    assert PrakteekTag(name="domain", value="cicd") in tags
    assert PrakteekTag(name="type", value="lockfile") in tags
    assert PrakteekTag(name="concern", value="security") in tags
    assert PrakteekTag(name="product", value="github") in tags


def test_depends_on(frontmatter_client: FrontmatterClient, practices_dir: str) -> None:
    prakteek_rule = frontmatter_client.read_file(path=f"{practices_dir}/javascript/tooling/nvm-semver/.prakteek/prakteek.md")
    depends_on = prakteek_rule.depends_on

    assert depends_on == ["com.nyo.prakteek.javascript.tooling.nvm"]


def test_manages_files(frontmatter_client: FrontmatterClient, practices_dir: str) -> None:
    prakteek_rule = frontmatter_client.read_file(path=f"{practices_dir}/cicd/common/codeowners/.prakteek/prakteek.md")
    managed_files = prakteek_rule.managed_files

    assert managed_files == ["CODEOWNERS"]
