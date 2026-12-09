from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTCreateBackupJobBackupType(StrEnum):
    ENTIREORGANIZATION = "EntireOrganization"
    SELECTEDITEMS = "SelectedItems"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
