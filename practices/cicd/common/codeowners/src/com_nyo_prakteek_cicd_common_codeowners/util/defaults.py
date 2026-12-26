from dataclasses import dataclass, field


@dataclass(frozen=True, kw_only=True)
class CodeOwnersRuleDefaults:
    DEFAULT_CODEOWNERS_HEADER: str = field(default="# This file is managed by a prakteek rule.")
