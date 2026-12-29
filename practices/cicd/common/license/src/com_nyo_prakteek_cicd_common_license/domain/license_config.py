from dataclasses import dataclass

from dagger import field, function, object_type


@object_type
@dataclass(kw_only=True)
class LicenseConfig:
    license: str = field()

    @function
    def to_str(self) -> str:
        return f"{self}"
