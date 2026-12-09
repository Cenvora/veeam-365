from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTRestoreStatus(StrEnum):
    FAILED = "Failed"
    SKIPPED = "Skipped"
    SUCCESS = "Success"
    WARNING = "Warning"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
