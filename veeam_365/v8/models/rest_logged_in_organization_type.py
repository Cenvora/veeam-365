from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTLoggedInOrganizationType(StrEnum):
    HYBRID = "Hybrid"
    OFFICE365 = "Office365"
    ONPREMISES = "OnPremises"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
