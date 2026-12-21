from dataclasses import dataclass

import dagger
from dagger import object_type


@object_type
@dataclass(frozen=True, kw_only=True)
class PrakteekConfigKeyValue:
    key: str = dagger.field()
    value: str = dagger.field()


@object_type
@dataclass(frozen=True, kw_only=True)
class PrakteekConfig:
    vals: list[PrakteekConfigKeyValue] = dagger.field(default=list)
