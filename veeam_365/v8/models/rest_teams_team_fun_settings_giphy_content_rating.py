from enum import StrEnum

from ..._lenient_enum import keep_unknown_value


class RESTTeamsTeamFunSettingsGiphyContentRating(StrEnum):
    MODERATE = "Moderate"
    STRICT = "Strict"
    UNKNOWNFUTUREVALUE = "UnknownFutureValue"

    _missing_ = classmethod(keep_unknown_value)

    def __str__(self) -> str:
        return str(self.value)
