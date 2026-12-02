from pathlib import Path

import pytest

from frontmatter_reader import FrontMatterReader
from prakteek_rule_finder import PrakteekRuleDiskFinder, PrakteekRuleFinder


@pytest.fixture
def practices_dir() -> str:
    return f"{Path(__file__).resolve().parent.parent.parent}/practices"


@pytest.fixture
def frontmatter_reader() -> FrontMatterReader:
    return FrontMatterReader()


@pytest.fixture
def prakteek_rule_finder(frontmatter_reader: FrontMatterReader) -> PrakteekRuleFinder:
    return PrakteekRuleDiskFinder(frontmatter_reader=frontmatter_reader)


def test_find_prakteek_rules(prakteek_rule_finder: PrakteekRuleFinder, practices_dir: str) -> None:
    prakteek_rules = prakteek_rule_finder.find_prakteek_rules(location=practices_dir)
    assert len(prakteek_rules) == 8
