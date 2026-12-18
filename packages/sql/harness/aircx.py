"""Ordinary installed AIRCx CLI routing; original hand requests and complete result comparison."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from conformance.aircx import compare as compare, decode_expected
from packages.sql.harness import aircx_artifact
from packages.sql.harness.apar_artifact import environment
from packages.sql.harness.vpacc import result as result
from scripts.aircx_sql_custody import IDS, PLAN, inventory

CASES = PLAN / "cases454.json"
CASE_SHA = "d731268c8635d6e7fbbe4b0256f4a5534efe1d80d56e2751417d1a9183d141e9"


class Literal(str):
    """Only the independent JSON lexical decoder creates unchanged numeric tokens."""


def literal(value):
    if type(value) is Literal:
        return str(value)
    if type(value) is dict:
        return (
            "{"
            + ",".join(
                json.dumps(k, ensure_ascii=True) + ":" + literal(v) for k, v in value.items()
            )
            + "}"
        )
    if type(value) is list:
        return "[" + ",".join(literal(v) for v in value) + "]"
    return json.dumps(value, ensure_ascii=True, allow_nan=False)


def matches(card):
    return type(card.get("id")) is str and card["id"] in IDS


def validate_batch(root):
    phases = set()
    for path, row in inventory(root).items():
        digest = hashlib.sha256((root / path).read_bytes()).hexdigest()
        phases.add(
            "positive"
            if digest == row["proposed"]
            else "default"
            if digest == row["before"]
            else "unknown"
        )
    if phases not in ({"default"}, {"positive"}):
        raise ValueError("AIRCx requires the exact all-seventeen capability batch")
    return next(iter(phases))


def validate_membership(root):
    raw = (root / CASES).read_bytes()
    if hashlib.sha256(raw).hexdigest() != CASE_SHA:
        raise ValueError("Original AIRCx454 inventory differs")
    rows = json.loads(raw)["cases"]
    paths = {
        p.relative_to(root).as_posix()
        for name in IDS
        for p in (root / "rules/aircx" / name[6:] / "vectors").glob("*/case.json")
    }
    if (
        len(rows) != 454
        or {r["path"] for r in rows} != paths
        or len({r["caseId"] for r in rows}) != 454
        or {r["conditionId"] for r in rows} != IDS
    ):
        raise ValueError("Original AIRCx454 membership differs")
    for row in rows:
        case = json.loads((root / row["path"]).read_bytes())
        if case["id"] != row["caseId"] or case["conditionId"] != row["conditionId"]:
            raise ValueError("Original AIRCx case identity differs")
        for pin in row["files"]:
            body = (root / pin["path"]).read_bytes()
            if len(body) != pin["bytes"] or hashlib.sha256(body).hexdigest() != pin["sha256"]:
                raise ValueError("Original AIRCx hand input/expected differs")
    return rows


def recipe(case_path):
    case = json.loads(case_path.read_bytes(), parse_int=Literal, parse_float=Literal)
    source = case["input"]
    if "rows" in source:
        frame = deepcopy(source)
    else:
        rows = []
        for block in source["blocks"]:
            for i in range(int(block["repeat"])):
                rows.append(
                    dict(
                        epochMicroseconds=str(
                            int(block["startMicroseconds"]) + i * int(block["stepMicroseconds"])
                        ),
                        values=deepcopy(block["values"]),
                    )
                )
        frame = dict(columns=deepcopy(source["columns"]), rows=rows)
    request = (
        literal(
            dict(frame=frame, aircx_binding=case["binding"], parameters=case.get("parameters"))
        ).encode("ascii")
        + b"\n"
    )
    expected = decode_expected(json.loads((case_path.parent / "expected.json").read_bytes()), frame)
    return request, expected


class Installed:
    def __init__(self, root, python, engine, dsn):
        if validate_batch(root) != "positive":
            raise ValueError("AIRCx SQL is unavailable")
        self.evidence = aircx_artifact.inspect(root, python)
        self.python = self.evidence["executableRequested"]
        self.engine, self.dsn = engine, dsn

    def evaluate(self, card, case, case_path, stream):
        request, expected = recipe(case_path)
        with tempfile.TemporaryDirectory(prefix="oba-aircx-normal-") as folder:
            path = Path(folder) / "request.json"
            path.write_bytes(request)
            command = [
                self.python,
                "-m",
                "aircx.cli",
                "--condition",
                card["id"],
                "--backend",
                self.engine,
                "--request",
                str(path),
            ]
            if self.dsn:
                command += ["--dsn", self.dsn]
            process = subprocess.run(command, env=environment(), capture_output=True, check=False)
        # Preserve first actual bytes before parsing, identity assertions or comparison.
        stream.write(
            json.dumps(
                dict(
                    ruleId=card["id"],
                    caseId=case["id"],
                    argv=command,
                    requestHex=request.hex(),
                    exit=process.returncode,
                    stdoutHex=process.stdout.hex(),
                    stderrHex=process.stderr.hex(),
                )
            )
            + "\n"
        )
        stream.flush()
        if process.returncode != 0:
            raise ValueError("Installed AIRCx CLI failed; first transport retained")
        actual = json.loads(process.stdout)
        if type(actual) is not dict or actual.get("conditionId") != card["id"]:
            raise ValueError("AIRCx CLI complete envelope identity differs")
        return compare(actual, expected)


def prepare(root, selected, args):
    cards = [card for card in selected if matches(card)]
    if not cards:
        return None
    if validate_batch(root) == "default":
        if len(cards) == len(selected):
            raise NotImplementedError("Selected AIRCx SQL is unavailable")
        return None
    if args.out.exists() or Path(str(args.out) + ".aircx-first.jsonl").exists():
        raise FileExistsError("Refuse existing AIRCx result/first-body sidecar")
    installed = Installed(root, args.aircx_python, args.engine, args.dsn)
    validate_membership(root)
    return installed


def open_stream(installed, out):
    if installed is None:
        return None
    out.parent.mkdir(parents=True, exist_ok=True)
    stream = Path(str(out) + ".aircx-first.jsonl").open("x")
    stream.write(json.dumps(dict(installedArtifact=installed.evidence)) + "\n")
    stream.flush()
    return stream
