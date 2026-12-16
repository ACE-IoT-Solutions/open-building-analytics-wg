"""Typed failures for the bounded PostgreSQL source-number and clock boundary."""


class CodecError(ValueError):
    def __init__(self, code: str, message: str, path: str = ""):
        self.code = code
        self.path = path
        super().__init__(message)
