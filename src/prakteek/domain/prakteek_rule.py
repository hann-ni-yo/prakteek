from dataclasses import dataclass

import dagger
from dagger import function, object_type


@dataclass(kw_only=True)
@object_type
class PrakteekTag:
    name: str = dagger.field()
    value: str = dagger.field()


@dataclass(kw_only=True)
@object_type
class PrakteekMetadataKeyValue:
    key: str = dagger.field()
    value: str = dagger.field()


@dataclass(kw_only=True)
@object_type
class PrakteekRuleMetadata:
    metadata: list[PrakteekMetadataKeyValue] = dagger.field(default=list)


@dataclass(kw_only=True)
@object_type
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
