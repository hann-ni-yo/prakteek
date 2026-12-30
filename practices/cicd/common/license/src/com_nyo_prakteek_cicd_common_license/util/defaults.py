from dataclasses import dataclass, field
from enum import StrEnum, auto


class AvailableLicenses(StrEnum):
    APACHE = auto()
    BSD = auto()
    GPL = auto()
    MIT = auto()


@dataclass(kw_only=True, frozen=True)
class LicenseDefaults:
    DEFAULT_LICENSE_HOLDER = ""
    DEFAULT_LICENSE_YEAR = "2026"
    DEFAULT_LICENSE: str = field(default=AvailableLicenses.MIT)
