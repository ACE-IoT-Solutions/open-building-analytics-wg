"""Typed boundary refusals; no fault verdicts are represented as errors."""


class Refusal(ValueError):
    def __init__(self, code: str, path: str):
        self.code = code
        self.path = path
        super().__init__(f"{code} at {path}")

    def envelope(self) -> dict:
        return {"error": {"code": self.code, "path": self.path}}


def pointer(value: str) -> str:
    return value.replace("~", "~0").replace("/", "~1")
