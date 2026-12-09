from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTRbacGroupType(StrEnum):
    DISTRIBUTION = "Distribution"
    DYNAMICDISTRIBUTION = "DynamicDistribution"
    OFFICE365 = "Office365"
    SECURITY = "Security"
    UNKNOWN = "Unknown"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
