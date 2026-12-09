from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTJobSessionObjectType(StrEnum):
    GROUP = "Group"
    SITE = "Site"
    TEAM = "Team"
    USER = "User"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
