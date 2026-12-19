"""Canonical ingress refusals are not Source natural errors."""


class AdmissionError(ValueError):
    def __init__(self, code, path):
        self.code, self.path = code, path
        super().__init__(code + " " + path)

    def envelope(self):
        return {"error": {"code": self.code, "path": self.path}}


def pointer(*parts):
    return "/" + "/".join(str(p).replace("~", "~0").replace("/", "~1") for p in parts)
