"""Ordinary conformance through the installed APAR public CSV/CLI boundary."""

import json
import hashlib
import math
from pathlib import Path
import struct
import subprocess
import tempfile

from scripts.apar_profiles import sql_capability_errors
from scripts.apar_sql_custody import IDS, inventory
from packages.sql.harness import apar_artifact


def matches(card):
    return card.get("id") in IDS


def validate_batch(root):
    records = inventory(root)
    states = []
    for relative, row in records.items():
        raw = (root / relative).read_bytes()
        states.append(
            "positive"
            if hashlib.sha256(raw).hexdigest() == row["proposed"]
            else "default"
            if hashlib.sha256(raw).hexdigest() == row["before"]
            else "unknown"
        )
        errors = sql_capability_errors(json.loads(raw), root)
        if errors:
            raise ValueError("; ".join(errors))
    if set(states) not in ({"positive"}, {"default"}):
        raise ValueError("APAR SQL must use its exact all28 unavailable or admitted card batch")
    return states[0]


class Installed:
    def __init__(self, root, python, engine, dsn):
        if validate_batch(root) != "positive":
            raise ValueError("APAR SQL is unavailable")
        self.evidence = apar_artifact.inspect(root, python)
        self.python = self.evidence["executableRequested"]
        self.profile = "oba-apar-" + engine + "-v1"
        self.dsn = dsn

    def evaluate(self, card, case, case_path, stream):
        # The gate in __init__ precedes these first input/config file accesses.
        members = raw_case_members(case_path.read_bytes())
        with tempfile.TemporaryDirectory(prefix="oba-apar-normal-") as folder:
            folder = Path(folder)
            for name, value in [
                ("binding", members["aparBinding"]),
                ("params", members.get("params", b"{}")),
            ]:
                with (folder / (name + ".json")).open("xb") as f:
                    f.write(value)
            command = [
                self.python,
                "-m",
                "apar.cli",
                "--rule",
                card["id"],
                "--profile",
                self.profile,
                "--format",
                "csv",
                "--clock",
                "utc",
                "--input",
                str(case_path.parent / "input.csv"),
                "--binding",
                str(folder / "binding.json"),
                "--params",
                str(folder / "params.json"),
            ]
            if self.dsn:
                command += ["--dsn", self.dsn]
            result = subprocess.run(
                command, env=apar_artifact.environment(), capture_output=True, check=False
            )
        # Flush the literal first transport result before decoding/projecting anything.
        stream.write(
            json.dumps(
                dict(
                    ruleId=card["id"],
                    caseId=case["id"],
                    argv=command,
                    exit=result.returncode,
                    stdoutHex=result.stdout.hex(),
                    stderrHex=result.stderr.hex(),
                )
            )
            + "\n"
        )
        stream.flush()
        if result.returncode:
            raise ValueError("Installed APAR public CLI refused; raw first result retained")
        return json.loads(result.stdout, parse_int=float)


def compare(actual, expected):
    """Independent Level2 three-field scope; preserve stronger five-field evidence separately."""
    if type(actual) is not dict or set(actual) != {
        "timeline",
        "raw",
        "confirmed",
        "summary",
        "diagnostics",
    }:
        return ["APAR public result requires its complete five-field envelope"]
    differences = []

    def walk(a, e, path):
        if type(e) in (int, float):
            if (
                type(a) not in (int, float)
                or not math.isfinite(a)
                or not math.isfinite(e)
                or struct.pack(">d", float(a)) != struct.pack(">d", float(e))
            ):
                differences.append(path + ": binary64 number differs")
        elif type(e) is dict:
            if type(a) is not dict or set(a) != set(e):
                differences.append(path + ": closed object differs")
                return
            for k in e:
                walk(a[k], e[k], path + "/" + k)
        elif type(e) is list:
            if type(a) is not list or len(a) != len(e):
                differences.append(path + ": ordered array differs")
                return
            for i, (x, y) in enumerate(zip(a, e, strict=True)):
                walk(x, y, path + "/" + str(i))
        elif type(a) is not type(e) or a != e:
            differences.append(path + ": scalar kind/value differs")

    for key in ("raw", "confirmed", "summary"):
        if key not in expected:
            differences.append("Independent APAR expected field absent: " + key)
        else:
            walk(actual[key], expected[key], "/" + key)
    return differences


def raw_case_members(raw):
    """Retain original config tokens, including signed zero and deferred numbers."""
    text = raw.decode("utf-8", errors="strict")
    decoder = json.JSONDecoder(
        parse_int=lambda _: None,
        parse_float=lambda _: None,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)),
    )

    def skip(position):
        while position < len(text) and text[position] in " \r\n\t":
            position += 1
        return position

    position = skip(0)
    if position == len(text) or text[position] != "{":
        raise ValueError("Canonical APAR case must be an object")
    position += 1
    members = {}
    while True:
        position = skip(position)
        if position < len(text) and text[position] == "}":
            if skip(position + 1) != len(text):
                raise ValueError("Trailing case input")
            return members
        key, position = decoder.raw_decode(text, position)
        position = skip(position)
        if type(key) is not str or text[position : position + 1] != ":":
            raise ValueError("Malformed canonical APAR case member")
        start = skip(position + 1)
        _, end = decoder.raw_decode(text, start)
        members[key] = text[start:end].encode("utf-8")
        position = skip(end)
        if text[position : position + 1] == ",":
            position += 1
            if text[skip(position) : skip(position) + 1] == "}":
                raise ValueError("Trailing canonical case comma")
        elif text[position : position + 1] != "}":
            raise ValueError("Malformed canonical APAR case delimiter")
