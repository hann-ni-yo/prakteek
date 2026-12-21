from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class PrakteekDefaults:
    DEFAULT_PRAKTEEK_RULE_LOCATION = ".prakteek/prakteek.md"
    DEFAULT_PRAKTEEK_CONFIG_LOCATION = ".prakteek/prakteek-config.json"
