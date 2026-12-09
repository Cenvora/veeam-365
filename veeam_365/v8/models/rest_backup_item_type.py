from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTBackupItemType(StrEnum):
    GROUP = "Group"
    MAILBOX = "Mailbox"
    ONEDRIVE = "OneDrive"
    SITE = "Site"
    TEAM = "Team"
    USER = "User"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
