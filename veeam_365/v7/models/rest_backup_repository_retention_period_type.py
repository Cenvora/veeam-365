from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTBackupRepositoryRetentionPeriodType(StrEnum):
    DAILY = "Daily"
    MONTHLY = "Monthly"
    YEARLY = "Yearly"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
