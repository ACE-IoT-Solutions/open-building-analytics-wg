"""Installed CLI parity, immutable-source custody and cold/post-import tamper refusals."""

from importlib import import_module
from pathlib import Path
import hashlib
import json
import subprocess
import sys
from typing import Any, cast

import psycopg

native = cast(Any, import_module("oba_ahu_screening_sql"))
binding = native.binding
transport = cast(Any, import_module("oba_ahu_screening_sql.transport"))
compare = cast(Any, import_module("oba_ahu_screening_sql.conformance")).compare
root, dsn, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
rows = []
for slug in binding.SLUGS:
    folder = root / "packages/python/tests/source_screening/fixtures/original" / slug / "fault"
    case = json.loads((folder / "case.json").read_bytes())
    stamps, columns = transport.read_csv(folder / "input.csv")
    payload = dict(
        timestampsUtc=stamps,
        columns=columns,
        parameters={**case["params"], "pollSeconds": case["pollSeconds"]},
        screeningBinding=case["binding"],
    )
    process = subprocess.run(
        [
            sys.executable,
            "-I",
            "-m",
            "oba_ahu_screening_sql",
            "--rule",
            case["ruleId"],
            "--dsn",
            dsn,
        ],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
    )
    assert process.returncode == 0, process.stderr
    assert not compare(
        json.loads(process.stdout), json.loads((folder / "expected.json").read_bytes())
    )
    rows.append(dict(ruleId=case["ruleId"], cliExactFaultEnvelope=True))
manifest = json.loads((binding.PACKAGE / "resources.json").read_bytes())
for name, digest in manifest.items():
    assert hashlib.sha256((binding.PACKAGE / name).read_bytes()).hexdigest() == digest
# Intentionally alter only this isolated installed variant; preserve bytes and restore afterward.
path = binding.PACKAGE / "upstream/sql/fdd/postgres/rules/ahu_ducthi.sql"
before = path.read_bytes()
try:
    path.write_bytes(before + b"\n-- independent physical tamper probe\n")

    def forbidden(*_, **__):
        raise AssertionError("Tampered source must not touch database")

    psycopg.connect = forbidden
    try:
        native.evaluate(
            "openfdd.ahu-ducthi",
            object(),
            object(),
            object(),
            screening_binding=object(),
            dsn=object(),
        )
    except native.ScreeningSQLError as error:
        assert error.code == "source_mismatch"
    else:
        raise AssertionError("Post-import source tamper accepted")
    code = """import psycopg
from oba_ahu_screening_sql import evaluate,ScreeningSQLError
def no(*a,**k):raise AssertionError('DSN touched')
psycopg.connect=no
try:evaluate('openfdd.ahu-ducthi',object(),object(),object(),screening_binding=object(),dsn=object())
except ScreeningSQLError as e:assert e.code=='source_mismatch';print(e.code)
else:raise AssertionError('Cold tamper accepted')
"""
    process = subprocess.run([sys.executable, "-I", "-c", code], text=True, capture_output=True)
    assert process.returncode == 0 and process.stdout.strip() == "source_mismatch", process.stderr
finally:
    path.write_bytes(before)
for name, digest in manifest.items():
    assert hashlib.sha256((binding.PACKAGE / name).read_bytes()).hexdigest() == digest
assert not any(k == "pandas" or k.startswith("open_building_analytics") for k in sys.modules)
out.write_text(
    json.dumps(
        dict(
            cli=rows,
            immutableResources=len(manifest),
            coldAndPostImportTamperRefusedBeforePayloadDsn=True,
            restoredSourceBytes=True,
            noPythonRustDetector=True,
        ),
        indent=2,
    )
    + "\n"
)
print("Installed CLI6 exact envelopes, source custody, cold/postimport tamper PASS")
