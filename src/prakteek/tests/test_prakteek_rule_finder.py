from pathlib import Path

import pytest

from prakteek.frontmatter_reader import FrontMatterReader
from prakteek.prakteek_rule_finder import PrakteekRuleDiskFinder, PrakteekRuleFinder


@pytest.fixture
def practices_dir() -> str:
    return str(Path(__file__).resolve().parents[3] / "practices")


@pytest.fixture
def frontmatter_reader() -> FrontMatterReader:
    return FrontMatterReader()


@pytest.fixture
def prakteek_rule_finder(frontmatter_reader: FrontMatterReader) -> PrakteekRuleFinder:
    return PrakteekRuleDiskFinder(frontmatter_reader=frontmatter_reader)


def test_find_prakteek_rules(prakteek_rule_finder: PrakteekRuleFinder, practices_dir: str) -> None:
    prakteek_rules = prakteek_rule_finder.find_prakteek_rules(location=practices_dir)
    assert len(prakteek_rules) == 8


def test_find_prakteek_rules_ignores_virtual_environments(prakteek_rule_finder: PrakteekRuleFinder, tmp_path: Path) -> None:
    venv_path = tmp_path / ".venv" / "lib"
    venv_path.mkdir(parents=True)
    (venv_path / "metadata.md").write_text("not a practice")

    assert prakteek_rule_finder.find_prakteek_rules(location=str(tmp_path)) == []


def test_find_prakteek_rules_ignores_pytest_cache(prakteek_rule_finder: PrakteekRuleFinder, tmp_path: Path) -> None:
    cache_path = tmp_path / ".pytest_cache"
    cache_path.mkdir()
    (cache_path / "README.md").write_text("not a practice")

    assert prakteek_rule_finder.find_prakteek_rules(location=str(tmp_path)) == []
