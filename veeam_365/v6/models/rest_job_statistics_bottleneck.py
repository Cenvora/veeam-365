from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTJobStatisticsBottleneck(StrEnum):
    DETECTING = "Detecting"
    NA = "NA"
    SOURCE = "Source"
    TARGET = "Target"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
