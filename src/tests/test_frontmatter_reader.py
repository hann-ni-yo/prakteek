from pathlib import Path

import pytest

from frontmatter_reader import FrontMatterReader, PrakteekTag


@pytest.fixture
def practices_dir() -> str:
    return f"{Path(__file__).resolve().parent.parent.parent!s}/practices"


@pytest.fixture
def frontmatter_reader() -> FrontMatterReader:
    return FrontMatterReader()


def test_name(frontmatter_reader: FrontMatterReader, practices_dir: str) -> None:
    prakteek_rule = frontmatter_reader.read_file(path=f"{practices_dir}/cicd/github/actions-lockfile.md")

    assert prakteek_rule.name == "com.nyo.prakteek.cicd.github.actions-lockfile"


def test_description(frontmatter_reader: FrontMatterReader, practices_dir: str) -> None:
    prakteek_rule = frontmatter_reader.read_file(path=f"{practices_dir}/cicd/github/actions-lockfile.md")

    assert prakteek_rule.description == "Github actions should have a lock file"


def test_tags(frontmatter_reader: FrontMatterReader, practices_dir: str) -> None:
    prakteek_rule = frontmatter_reader.read_file(path=f"{practices_dir}/cicd/github/actions-lockfile.md")
    tags = prakteek_rule.tags

    assert len(tags) == 4
    assert PrakteekTag(name="domain", value="cicd") in tags
    assert PrakteekTag(name="type", value="lockfile") in tags
    assert PrakteekTag(name="concern", value="security") in tags
    assert PrakteekTag(name="product", value="github") in tags


def test_depends_on(frontmatter_reader: FrontMatterReader, practices_dir: str) -> None:
    prakteek_rule = frontmatter_reader.read_file(path=f"{practices_dir}/javascript/tooling/nvm-semver.md")
    depends_on = prakteek_rule.depends_on

    assert depends_on == ["com.nyo.prakteek.javascript.tooling.nvm"]
