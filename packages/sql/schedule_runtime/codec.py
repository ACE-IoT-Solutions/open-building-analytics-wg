"""Iterative source JSON ownership: deferred NUMBER, decoded last duplicate, no borrowed depth cap."""

import json
import re
from typing import Any, cast

from .errors import Refusal

NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:[.][0-9]+)?(?:[eE][+-]?[0-9]+)?")
SPACE = " \t\r\n"


class Number(str):
    """Decoder-owned NUMBER witness, never an admitted STRING identity."""


class SyntaxFailure(ValueError):
    pass


class Decoder:
    def __init__(self, text):
        self.text = text
        self.index = 0
        self.stack = []
        self.result = None
        self.started = False

    def whitespace(self):
        while self.index < len(self.text) and self.text[self.index] in SPACE:
            self.index += 1

    def character(self):
        if self.index >= len(self.text):
            raise SyntaxFailure
        return self.text[self.index]

    def string(self):
        if self.character() != '"':
            raise SyntaxFailure
        value, self.index = cast(Any, json.decoder).scanstring(self.text, self.index + 1, True)
        return value

    def attach(self, value):
        if not self.stack:
            if self.started:
                raise SyntaxFailure
            self.result = value
            self.started = True
        else:
            frame = self.stack[-1]
            if frame["kind"] == "array":
                frame["value"].append(value)
            else:
                # Assignment deliberately implements last DECODED duplicate, not first/raw spelling.
                frame["value"][frame["key"]] = value
            frame["state"] = "after"

    def value(self):
        char = self.character()
        if char in "[{":
            is_array = char == "["
            value = [] if is_array else {}
            self.attach(value)
            self.stack.append(
                {
                    "kind": "array" if is_array else "object",
                    "value": value,
                    "state": "value_or_end" if is_array else "key_or_end",
                    "key": None,
                }
            )
            self.index += 1
            return
        if char == '"':
            self.attach(self.string())
            return
        for token, value in (("null", None), ("true", True), ("false", False)):
            if self.text.startswith(token, self.index):
                self.index += len(token)
                self.attach(value)
                return
        match = NUMBER.match(self.text, self.index)
        if match is None:
            raise SyntaxFailure
        self.index = match.end()
        self.attach(Number(match[0]))

    def run(self):
        while True:
            self.whitespace()
            if not self.started:
                self.value()
                continue
            if not self.stack:
                if self.index != len(self.text):
                    raise SyntaxFailure
                return self.result
            frame = self.stack[-1]
            char = self.character()
            state = frame["state"]
            if frame["kind"] == "array":
                if state == "value_or_end" and char == "]":
                    self.index += 1
                    self.stack.pop()
                elif state in ("value_or_end", "value"):
                    self.value()
                elif char == ",":
                    self.index += 1
                    frame["state"] = "value"
                elif char == "]":
                    self.index += 1
                    self.stack.pop()
                else:
                    raise SyntaxFailure
            elif state in ("key_or_end", "key"):
                if state == "key_or_end" and char == "}":
                    self.index += 1
                    self.stack.pop()
                else:
                    frame["key"] = self.string()
                    frame["state"] = "colon"
            elif state == "colon":
                if char != ":":
                    raise SyntaxFailure
                self.index += 1
                frame["state"] = "value"
            elif state == "value":
                self.value()
            elif char == ",":
                self.index += 1
                frame["state"] = "key"
            elif char == "}":
                self.index += 1
                self.stack.pop()
            else:
                raise SyntaxFailure


def decode(raw):
    try:
        if type(raw) is bytes:
            text = raw.decode("utf-8", errors="strict")
        elif type(raw) is str:
            raw.encode("utf-8", errors="strict")
            text = raw
        else:
            raise SyntaxFailure
        return Decoder(text).run()
    except (UnicodeError, ValueError):
        raise Refusal(None, "request_shape", "", "Request must be strict JSON.") from None
