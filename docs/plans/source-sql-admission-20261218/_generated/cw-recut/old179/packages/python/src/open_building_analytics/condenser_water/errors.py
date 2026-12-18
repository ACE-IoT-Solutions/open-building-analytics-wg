"""Dedicated primary CW3 diagnostic envelope; never a PostgreSQL error mapping."""

from typing import Any

PROFILE = "openfdd-condenser-water-pandas-16b34032-v1"
RULES = ("openfdd.cw-apr-1", "openfdd.cw-fan-1", "openfdd.cw-opt-1")


class CondenserWaterError(ValueError):
    def __init__(self, code: str, path: str, message: str, *, source_type: str | None = None):
        super().__init__(message)
        self.code, self.path, self.message = code, path, message
        self.source_type = source_type

    def wire(self, selector: object) -> dict[str, Any]:
        value: dict[str, Any] = {
            "profileId": PROFILE,
            "ruleId": selector if type(selector) is str else "",
            "code": self.code,
            "path": self.path,
            "message": self.message,
        }
        if self.source_type is not None:
            value.update(phase="physical", sourceType=self.source_type)
        return {"error": value}


def unavailable() -> CondenserWaterError:
    return CondenserWaterError(
        "profile_unavailable", "", "Named primary CW3 profile is unavailable."
    )
