"""Full source-protocol refusal identity; infrastructure exceptions are not screen verdicts."""

PROFILE = "openfdd-schedule-runtime-pg17.12-source-v1"


class Refusal(ValueError):
    def __init__(self, source, kind, path, message):
        super().__init__(message)
        self.source = source
        self.error = {"kind": kind, "path": path, "message": message}

    def envelope(self):
        return {"profile": PROFILE, "ruleId": self.source, "error": self.error}
