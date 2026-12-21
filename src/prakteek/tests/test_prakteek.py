from dagger_clients.core import Workspace, core

from prakteek import Prakteek
from prakteek.domain.prakteek_config import PrakteekConfig, PrakteekConfigKeyValue
from prakteek.domain.prakteek_rule import PrakteekRule


async def _get_ws() -> Workspace:
    return core().current_workspace()


def _get_rule() -> PrakteekRule:
    return PrakteekRule(
        name="such-rule.omg.big-things-to-solve",
        description="I'm stoked for this lasagna",
    )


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

    config = await prakteek.get_prakteek_rule_config(rule=_get_rule())

    assert config.vals == []


async def test_get_rule_config_when_no_config() -> None:
    ws = await _get_ws()
    prakteek = Prakteek.create(ws=ws)

    config = await prakteek.get_prakteek_rule_config(rule=_get_rule())

    assert config.vals == []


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

    config = await prakteek.get_prakteek_rule_config(rule=_get_rule())

    assert config == PrakteekConfig(
        vals=[
            PrakteekConfigKeyValue(key="we-need", value="to-cook"),
            PrakteekConfigKeyValue(key="no-more", value="half measures"),
        ]
    )
