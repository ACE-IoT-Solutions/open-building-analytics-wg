"""Completed-window refusals are not fault verdicts."""

PROFILE = "oba-aircx-pnnl27338-corrected-v1"


class Refusal(Exception):
    def __init__(self, code, path):
        super().__init__(code + ": " + path)
        self.code = code
        self.path = path

    def envelope(self):
        return {"error": {"code": self.code, "path": self.path}}


def pointer(key):
    return str(key).replace("~", "~0").replace("/", "~1")
