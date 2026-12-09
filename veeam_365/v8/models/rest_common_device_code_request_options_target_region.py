from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTCommonDeviceCodeRequestOptionsTargetRegion(StrEnum):
    CHINA = "China"
    GERMANY = "Germany"
    USDEFENCE = "USDefence"
    USGOVERNMENT = "USGovernment"
    WORLDWIDE = "Worldwide"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
