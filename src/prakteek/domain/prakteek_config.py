from dataclasses import dataclass

import dagger
from dagger import object_type


@dataclass(kw_only=True)
@object_type
class PrakteekConfigKeyValue:
    key: str = dagger.field()
    value: str = dagger.field()


@dataclass(kw_only=True)
@object_type
class PrakteekConfig:
    vals: list[PrakteekConfigKeyValue] = dagger.field(default=list)
