"""Versioned public OA-1 refusal envelope; no partial scientific result."""

PROFILE = "openfdd-minimum-oa-postgres-16b34032-v1"
RULE = "openfdd.oa-1"


class MinimumOaError(ValueError):
    """Typed canonical refusal for the dedicated aggregate-only profile."""

    def __init__(self, code: str, path: str, message: str, source_sql_state: str | None = None):
        self.code, self.path = code, path
        self.message, self.source_sql_state = message, source_sql_state
        super().__init__(message)

    def envelope(self) -> dict:
        """Return the exact selected-contract envelope, without inspecting payload."""
        return {
            "profileId": PROFILE,
            "ruleId": RULE,
            "error": {
                "code": self.code,
                "path": self.path,
                "message": self.message,
                "sourceSqlState": self.source_sql_state,
            },
        }


def unavailable() -> MinimumOaError:
    return MinimumOaError("profile_unavailable", "", "OA-1 profile is unavailable.")
