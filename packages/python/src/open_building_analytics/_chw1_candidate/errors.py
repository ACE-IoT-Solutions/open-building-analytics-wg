"""Private CHW-1 errors, not a registered public diagnostic ABI."""


class Chw1Error(ValueError):
    def __init__(self, code: str, path: str, message: str, sqlstate: str | None = None):
        self.code, self.path, self.sqlstate = code, path, sqlstate
        super().__init__(message)
