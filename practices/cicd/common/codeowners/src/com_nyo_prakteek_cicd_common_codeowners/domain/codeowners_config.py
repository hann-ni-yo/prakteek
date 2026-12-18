from dataclasses import dataclass

from dagger import function, object_type


@object_type
@dataclass(frozen=True, kw_only=True)
class CodeownersConfig:
    maintainers: list[str]

    @function
    def to_str(self) -> str:
        return f"{self}"
