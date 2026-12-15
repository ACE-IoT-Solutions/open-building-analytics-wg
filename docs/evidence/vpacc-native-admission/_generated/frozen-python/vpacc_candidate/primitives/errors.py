"""Typed failures for the pure finite-number boundary."""


class CodecError(ValueError):
    def __init__(self, code: str, message: str, path: str = ""):
        self.code = code
        self.path = path
        super().__init__(message)
