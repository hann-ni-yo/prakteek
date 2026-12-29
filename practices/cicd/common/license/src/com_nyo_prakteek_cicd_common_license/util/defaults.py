from dataclasses import dataclass, field
from enum import StrEnum, auto


class AvailableLicenses(StrEnum):
    MIT = auto()
    BSD = auto()
    GPL = auto()
    APACHE = auto()


@dataclass(kw_only=True, frozen=True)
class LicenseDefaults:
    DEFAULT_LICENSE: str = field(default=AvailableLicenses.MIT)
