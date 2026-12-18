"""Original73 ordinary installed public VPACC routes, whole independent rich ABI."""

import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from conformance.vpacc import compare as compare, rich_expected
from packages.sql.harness.apar import raw_case_members
from packages.sql.harness.apar_artifact import environment
from packages.sql.harness import vpacc_artifact
from scripts.vpacc_sql_custody import IDS, NAMES, inventory


def matches(card):
    return type(card.get("id")) is str and card["id"] in IDS


def validate_batch(root):
    rows = inventory(root)
    states = []
    for path, r in rows.items():
        h = hashlib.sha256((root / path).read_bytes()).hexdigest()
        states.append(
            "positive" if h == r["proposed"] else "default" if h == r["before"] else "unknown"
        )
    if set(states) not in ({"default"}, {"positive"}):
        raise ValueError("VPACC requires exact all-three metadata batch")
    return states[0]


class Installed:
    def __init__(self, root, python, engine, dsn):
        if validate_batch(root) != "positive":
            raise ValueError("VPACC SQL is unavailable")
        self.evidence = vpacc_artifact.inspect(root, python)
        self.python = self.evidence["executableRequested"]
        self.profile = "oba-vpacc-" + engine + "-v1"
        self.dsn = dsn
        self.root = root

    def expected(self, case_path):
        # Independent case-ledger source/hash ownership, not the old S/T-only subset.
        return rich_expected(self.root, case_path)

    def evaluate(self, card, case, case_path, stream):
        members = raw_case_members(case_path.read_bytes())
        with tempfile.TemporaryDirectory(prefix="oba-vpacc-normal-") as folder:
            folder = Path(folder)
            command = [
                self.python,
                "-m",
                "vpacc.cli",
                "--rule",
                card["id"],
                "--profile",
                self.profile,
            ]
            if self.dsn:
                command += ["--dsn", self.dsn]
            if "typedInput" in case:
                # Only the explicitly declared original discriminator selects typed input.
                typed = case_path.parent / case["typedInput"]["path"]
                frame = typed.read_bytes()
                request = (
                    b'{"ruleId":'
                    + json.dumps(card["id"]).encode()
                    + b',"frame":'
                    + frame
                    + b',"params":'
                    + members.get("params", b"null")
                    + b',"vpaccBinding":'
                    + members["vpaccBinding"]
                    + b"}"
                )
                with (folder / "request.json").open("xb") as f:
                    f.write(request)
                command += ["--json", str(folder / "request.json")]
                transport = dict(
                    kind="original-declared-typed-via-public-json",
                    originalPath=str(typed),
                    originalSha256=hashlib.sha256(frame).hexdigest(),
                    requestHex=request.hex(),
                )
            else:
                for name, raw in [
                    ("binding", members["vpaccBinding"]),
                    ("params", members.get("params", b"null")),
                ]:
                    with (folder / (name + ".json")).open("xb") as f:
                        f.write(raw)
                csv = case_path.parent / "input.csv"
                command += [
                    "--csv",
                    str(csv),
                    "--binding",
                    str(folder / "binding.json"),
                    "--params",
                    str(folder / "params.json"),
                ]
                transport = dict(
                    kind="original-csv",
                    originalPath=str(csv),
                    originalSha256=hashlib.sha256(csv.read_bytes()).hexdigest(),
                    bindingHex=members["vpaccBinding"].hex(),
                    paramsHex=members.get("params", b"null").hex(),
                )
            result = subprocess.run(command, env=environment(), capture_output=True, check=False)
        stream.write(
            json.dumps(
                dict(
                    ruleId=card["id"],
                    caseId=case["id"],
                    argv=command,
                    transport=transport,
                    exit=result.returncode,
                    stdoutHex=result.stdout.hex(),
                    stderrHex=result.stderr.hex(),
                )
            )
            + "\n"
        )
        stream.flush()
        if result.returncode not in (0, 2):
            raise ValueError("Installed VPACC CLI process refused; first transport retained")
        body = json.loads(result.stdout, parse_int=float)
        if type(body) is not dict or ("error" in body) != (result.returncode == 2):
            raise ValueError("VPACC CLI status/envelope mismatch")
        return body


def validate_membership(root):
    """Closed original73 identities and hand hashes, retaining the explicit discriminator."""
    authority = root / "docs/evidence/vpacc-sql-native-20261217/_generated/authority-before.json"
    raw = authority.read_bytes()
    if (
        hashlib.sha256(raw).hexdigest()
        != "fe55d154a333cc38b9939e29203164180eaa11c35024e04413772c233ee122b1"
    ):
        raise ValueError("Original VPACC authority inventory differs")
    pins = {r["path"]: r for r in json.loads(raw)["files"]}
    ledger = root / "docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json"
    ledger_raw = ledger.read_bytes()
    ledger_pin = pins[ledger.relative_to(root).as_posix()]
    if (
        len(ledger_raw) != ledger_pin["bytes"]
        or hashlib.sha256(ledger_raw).hexdigest() != ledger_pin["sha256"]
    ):
        raise ValueError("Original VPACC rich hand ledger differs")
    rows = json.loads(ledger_raw)
    if len(rows) != 73 or len({r["sourceCase"] for r in rows}) != 73:
        raise ValueError("Original VPACC73 ledger membership differs")
    current = {
        p.relative_to(root).as_posix()
        for n in NAMES
        for p in (root / "rules/vpacc" / n / "vectors").glob("*/case.json")
    }
    if current != {r["sourceCase"] for r in rows}:
        raise ValueError("Original VPACC73 source identities differ")
    for r in rows:
        inputs = [r["sourceCase"], r["sourceInput"]]
        case = json.loads((root / r["sourceCase"]).read_bytes())
        if "typedInput" in case:
            inputs.append((Path(r["sourceCase"]).parent / case["typedInput"]["path"]).as_posix())
        for path in inputs:
            content = (root / path).read_bytes()
            if (
                len(content) != pins[path]["bytes"]
                or hashlib.sha256(content).hexdigest() != pins[path]["sha256"]
            ):
                raise ValueError("Original VPACC case/input bytes differ")
        if (
            hashlib.sha256((root / r["richExpected"]).read_bytes()).hexdigest()
            != r["richExpectedSha256"]
        ):
            raise ValueError("VPACC independent rich hand body differs")
    return rows


def prepare(root, selected, args):
    cards = [card for card in selected if matches(card)]
    if not cards:
        return None
    phase = validate_batch(root)
    if phase == "default":
        if len(cards) == len(selected):
            raise NotImplementedError("Selected VPACC SQL is unavailable")
        return None
    if args.out.exists() or Path(str(args.out) + ".vpacc-first.jsonl").exists():
        raise FileExistsError("Refuse existing VPACC result/first-body sidecar")
    installed = Installed(root, args.vpacc_python, args.engine, args.dsn)
    validate_membership(root)
    return installed


def open_stream(installed, out):
    if installed is None:
        return None
    out.parent.mkdir(parents=True, exist_ok=True)
    stream = Path(str(out) + ".vpacc-first.jsonl").open("x")
    stream.write(json.dumps(dict(installedArtifact=installed.evidence)) + "\n")
    stream.flush()
    return stream


def result(installed, card, case, errors, engine, runtime):
    return dict(
        ruleId=card["id"],
        caseId=case["id"],
        level=2,
        **{"pass": not errors},
        differences=errors,
        implementationVersion="0.1.0",
        runtimeVersion=(
            "DuckDB " + installed.evidence["runtimeDistributions"]["duckdb"]
            if engine == "duckdb"
            else runtime
        ),
    )
