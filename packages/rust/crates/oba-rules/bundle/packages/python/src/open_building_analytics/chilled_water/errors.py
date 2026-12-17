"""Dedicated aggregate-only CHW refusal envelope; no successful partial groups."""

PROFILE = "openfdd-chw-low-dt-postgres-16b34032-v1"
RULE = "openfdd.chw-1"


class ChilledWaterError(ValueError):
    def __init__(self, code: str, path: str, message: str, sql_state: str | None = None):
        self.code, self.path, self.message, self.sql_state = code, path, message, sql_state
        super().__init__(message)

    def envelope(self) -> dict:
        error = {"code": self.code, "path": self.path, "message": self.message}
        if self.sql_state is not None:
            error["sqlState"] = self.sql_state
        return {"profileId": PROFILE, "ruleId": RULE, "error": error}


def unavailable() -> ChilledWaterError:
    return ChilledWaterError("profile_unavailable", "", "CHW-1 profile is unavailable.")
