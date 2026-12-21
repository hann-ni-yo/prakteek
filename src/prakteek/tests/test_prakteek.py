from dagger_clients.core import Workspace, core

from prakteek import Prakteek
from prakteek.domain.prakteek_rule import PrakteekRule


async def _get_ws() -> Workspace:
    return core().current_workspace()


async def test_get_rule_location() -> None:
    ws = await _get_ws()
    prakteek = Prakteek.create(ws=ws)

    location = prakteek.get_prakteek_rule_location()

    assert location == ".prakteek/prakteek.md"


async def test_get_config_location() -> None:
    ws = await _get_ws()
    prakteek = Prakteek.create(ws=ws)

    location = prakteek.get_prakteek_config_location()

    assert location == ".prakteek/prakteek-config.json"


async def test_get_config_when_no_config() -> None:
    ws = await _get_ws()
    prakteek = Prakteek.create(ws=ws)

    config = await prakteek.get_prakteek_config()

    assert config == {}


async def test_get_config() -> None:
    ws = (await _get_ws()).with_new_file(
        ".prakteek/prakteek-config.json",
        """
        {
            "such-config": "much-wow"
        }
    """,
    )
    prakteek = Prakteek.create(ws=ws)

    config = await prakteek.get_prakteek_config()

    assert config == {"such-config": "much-wow"}


async def test_get_rule_config_when_no_config() -> None:
    ws = await _get_ws()
    prakteek = Prakteek.create(ws=ws)

    config = await prakteek.get_prakteek_rule_config(
        rule=PrakteekRule(
            name="such-rule.omg.big-things-to-solve",
            description="I'm stoked for this lasagna",
        )
    )

    assert config == {}


async def test_get_rule_config() -> None:
    ws = (await _get_ws()).with_new_file(
        ".prakteek/prakteek-config.json",
        """
        {
            "unrelated-config": {
                "such-not-related": "much Walt Whitman"
            },
            "such-rule.omg.big-things-to-solve": {
                "we-need": "to-cook",
                "no-more": "half measures"
            }
        }
    """,
    )
    prakteek = Prakteek.create(ws=ws)

    config = await prakteek.get_prakteek_rule_config(
        rule=PrakteekRule(
            name="such-rule.omg.big-things-to-solve",
            description="I'm stoked for this lasagna",
        )
    )

    assert config == {"we-need": "to-cook", "no-more": "half measures"}
