"""Named profile diagnostic convention; physical availability is separate from caller input."""

PROFILE = "oba-zone-comfort-si-pandas-v1"
RULES = ("openfdd.zone-co2-hi", "openfdd.zone-rh", "openfdd.zone-temp-sp")
ENTRYPOINT = "packages/python/src/open_building_analytics/zone_comfort/__init__.py"


class ZoneComfortError(ValueError):
    def __init__(self, code: str, path: str, message: str):
        super().__init__(message)
        self.code, self.path, self.message = code, path, message

    def wire(self):
        return {
            "error": dict(profileId=PROFILE, code=self.code, path=self.path, message=self.message)
        }


def unavailable():
    return ZoneComfortError(
        "profile_unavailable", "", "Named canonical zone comfort profile is unavailable."
    )
