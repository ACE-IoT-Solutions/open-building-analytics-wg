"""Explicit static JSON-table types; no numerical interpretation."""

from typing import NotRequired, TypedDict


class InputRow(TypedDict):
    timestampUtc: NotRequired[str]
    epochMicroseconds: NotRequired[str]
    values: dict[str, object]


class InputTable(TypedDict):
    columns: list[str]
    rows: list[InputRow]
