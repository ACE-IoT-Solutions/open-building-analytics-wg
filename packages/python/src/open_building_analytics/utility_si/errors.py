"""Prospective typed boundary errors; no Source diagnostic identity claim."""


class UtilitySIError(Exception):
    def __init__(self, code, path, message):
        super().__init__(message)
        self.code, self.path, self.message = code, path, message
