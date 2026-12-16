"""JSONL fixture formatting must not repair malformed JSON or round source numbers."""

import json

import pytest

from scripts.rust_package.cli_check import jsonl_line


def test_raw_number_tokens_duplicates_and_escaped_string_survive():
    raw = '{\n"n":-0,\r\n"n":9007199254740993,\n"tiny":-1e-400,\n"s":"α\\n\\""\n}'
    line = jsonl_line(raw)
    assert line == '{ "n":-0,  "n":9007199254740993, "tiny":-1e-400, "s":"α\\n\\"" }'
    assert json.loads(line) == json.loads(raw)


@pytest.mark.parametrize("raw", ['{"n":1\n2}', '{"n":1\ne3}', '{"n":tru\ne}'])
def test_invalid_token_boundaries_remain_invalid(raw):
    with pytest.raises(json.JSONDecodeError):
        json.loads(raw)
    with pytest.raises(json.JSONDecodeError):
        json.loads(jsonl_line(raw))


def test_unrepresentable_literal_newline_is_refused():
    with pytest.raises(ValueError, match="cannot be a JSONL record"):
        jsonl_line('{"s":"literal\nnewline"}')
