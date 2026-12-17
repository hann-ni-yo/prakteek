from dataclasses import dataclass, field

from dagger import function, object_type


@object_type
@dataclass(frozen=True, kw_only=True)
class PrakteekTag:
    name: str
    value: str


@object_type
@dataclass(frozen=True, kw_only=True)
class PrakteekRuleMetadata:
    metadata: dict[str, str] = field(default_factory=dict)


@object_type
@dataclass(frozen=True, kw_only=True)
class PrakteekRule:
    name: str
    description: str
    tags: list[PrakteekTag] = field(default_factory=list)
    depends_on: list[str] = field(default_factory=list)
    managed_files: list[str] = field(default_factory=list)
    metadata: PrakteekRuleMetadata = field(default_factory=PrakteekRuleMetadata)

    @function
    def to_str(self) -> str:
        return f"{self}"
