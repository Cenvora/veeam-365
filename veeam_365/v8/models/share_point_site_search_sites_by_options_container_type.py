from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class SharePointSiteSearchSitesByOptionsContainerType(StrEnum):
    LIBRARY = "Library"
    LIST = "List"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
