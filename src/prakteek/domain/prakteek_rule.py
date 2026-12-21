from dataclasses import dataclass

import dagger
from dagger import function, object_type


@object_type
@dataclass(frozen=True, kw_only=True)
class PrakteekTag:
    name: str = dagger.field()
    value: str = dagger.field()


@object_type
@dataclass(frozen=True, kw_only=True)
class PrakteekMetadataKeyValue:
    key: str = dagger.field()
    value: str = dagger.field()


@object_type
@dataclass(frozen=True, kw_only=True)
class PrakteekRuleMetadata:
    metadata: list[PrakteekMetadataKeyValue] = dagger.field(default=list)


@object_type
@dataclass(frozen=True, kw_only=True)
class PrakteekRule:
    name: str = dagger.field()
    description: str = dagger.field()
    tags: list[PrakteekTag] = dagger.field(default=list)
    depends_on: list[str] = dagger.field(default=list)
    managed_files: list[str] = dagger.field(default=list)
    metadata: PrakteekRuleMetadata = dagger.field(default=PrakteekRuleMetadata)

    @function
    def to_str(self) -> str:
        return f"{self}"
