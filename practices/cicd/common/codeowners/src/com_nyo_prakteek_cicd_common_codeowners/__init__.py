from __future__ import annotations

from dataclasses import dataclass

from dagger import check, function, object_type
from dagger_clients.core import Workspace
from dagger_clients.prakteek import prakteek


@object_type
@dataclass(kw_only=True)
class ComNyoPrakteekCicdCommonCodeowners:
    @function
    @check
    async def check(self, ws: Workspace) -> None:
        prakteek(ws=ws).validate_rule()
