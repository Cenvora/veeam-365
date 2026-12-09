from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTRestoreSessionEventStatus(StrEnum):
    CANCELLED = "Cancelled"
    FAILED = "Failed"
    RUNNING = "Running"
    SKIPPED = "Skipped"
    SUCCESS = "Success"
    WARNING = "Warning"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
