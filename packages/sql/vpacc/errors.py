"""Owned VPACC error codes and exact RFC6901 paths."""

POLICY = "oba-vpacc-6964-corrected-60s-v1"


class Refusal(ValueError):
    def __init__(self, code, path):
        self.code = code
        self.path = path
        super().__init__(code + ": " + path)

    def envelope(self):
        return {"policyId": POLICY, "error": {"code": self.code, "path": self.path}}


def pointer(parent, key):
    return parent + "/" + key.replace("~", "~0").replace("/", "~1")
