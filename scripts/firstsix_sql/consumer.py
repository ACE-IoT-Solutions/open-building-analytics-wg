"""Outside-checkout frozen-data consumer; no expected writer or detector fallback."""

from pathlib import Path
import json
import sys
import hashlib
import struct
from collections import Counter
import psycopg
from importlib import import_module
from typing import Any, cast

# The consumer runs only after installation/extraction outside the checkout.
native = cast(Any, import_module("oba_ahu_screening_sql"))
evaluate, ScreeningSQLError = native.evaluate, native.ScreeningSQLError
read_csv = cast(Any, import_module("oba_ahu_screening_sql.transport")).read_csv

R = Path(sys.argv[1])
DSN = sys.argv[2]
OUT = Path(sys.argv[3])
B = R / "docs/evidence/openfdd-ahu-screening-admission"
rows = []
assert not any(k == "pandas" or k.startswith("open_building_analytics") for k in sys.modules)
index = json.loads((R / "index.json").read_bytes())
for name, digest in index["pins"].items():
    assert hashlib.sha256((R / name).read_bytes()).hexdigest() == digest, name


def equal(a, e):
    if type(e) is dict:
        return (
            type(a) is dict and a.keys() == e.keys() and all(equal(a[k], v) for k, v in e.items())
        )
    if type(e) is list:
        return type(a) is list and len(a) == len(e) and all(equal(x, y) for x, y in zip(a, e))
    if type(e) in (int, float):
        return type(a) in (int, float) and struct.pack(">d", float(a)) == struct.pack(
            ">d", float(e)
        )
    return type(a) is type(e) and a == e


for item in index["cases"]:
    folder = R / item["path"]
    c = json.loads((folder / "case.json").read_bytes())
    stamps, cols = read_csv(folder / "input.csv")
    params = dict(c["params"])
    if c.get("pollSeconds") is not None:
        params["pollSeconds"] = c["pollSeconds"]
    try:
        a = evaluate(
            item["ruleId"],
            stamps,
            cols,
            params,
            screening_binding=c.get("binding", c.get("screeningBinding")),
            dsn=DSN,
        )
    except ScreeningSQLError as error:
        assert error.sqlstate is not None, (item, error.code, error.path)
        a = dict(profileId=native.binding.PROFILE, error=error.envelope())
    expected = json.loads((folder / "expected.json").read_bytes())
    assert equal(a, expected), (item, a, expected)
    rows.append(
        dict(lane=item["lane"], ruleId=item["ruleId"], caseId=item["caseId"], passed=True, actual=a)
    )


def base(slug):
    p = R / "packages/python/tests/source_screening/fixtures/original" / slug / "fault"
    c = json.loads((p / "case.json").read_bytes())
    stamps, cols = read_csv(p / "input.csv")
    return dict(
        id=c["ruleId"],
        input=dict(timestamps=stamps, columns=cols),
        params={**c["params"], "pollSeconds": c["pollSeconds"]},
        screeningBinding=c["binding"],
    )


def run(q):
    try:
        stamps = [
            t["value"] if type(t) is dict and t.get("kind") in ["Utc", "Seconds"] else t
            for t in q["input"]["timestamps"]
        ]
        return dict(
            result=evaluate(
                q["id"],
                stamps,
                q["input"]["columns"],
                q["params"],
                screening_binding=q["screeningBinding"],
                dsn=DSN,
            )
        )
    except ScreeningSQLError as e:
        return dict(error=e.envelope())


def check(lane, name, q, e):
    a = run(q)
    passed = True
    if "code" in e:
        passed = a.get("error", {}).get("code") == e["code"] and (
            "path" not in e or a["error"]["path"] == e["path"]
        )
    elif e.get("errorAny"):
        passed = "error" in a
    elif e.get("accepted") is False:
        passed = "error" in a
    else:
        passed = "result" in a
        if passed and "reason" in e:
            passed = a["result"]["summary"]["reason"] == e["reason"]
        if passed and "rawAll" in e:
            passed = all(v is e["rawAll"] for v in a["result"]["raw"])
        if passed and e.get("sourceNull"):
            passed = a["result"]["sourceSummary"] is None
    rows.append(dict(lane=lane, id=name, passed=passed, expected=e, actual=a))
    if not passed:
        print(rows[-1], flush=True)


for path in sorted((B / "parameter-admission-controls").glob("*.json")):
    if path.name == "index.json":
        continue
    for c in json.loads(path.read_bytes())["controls"]:
        q = base(path.stem)
        q["params"][c["parameter"]] = c["value"]
        check("parameters", c["id"], q, c["expected"])
for c in json.loads((B / "column-admission-controls.json").read_bytes())["controls"]:
    slug = c["baseFixture"].split("/rules/")[1].split("/")[0]
    q = base(slug)
    q["input"]["columns"].pop(c["deleteColumn"])
    check("columns", c["id"], q, c["expected"])
for text in (
    (R / "docs/evidence/source-screening-rust-config-overlay/hand-controls-v2.jsonl")
    .read_text()
    .splitlines()
):
    c = json.loads(text)
    check("typed", c["id"], c["request"], c["expected"])

assert all(r["passed"] for r in rows)
assert dict(Counter(r["lane"] for r in rows)) == {
    "public": 159,
    "private:original": 163,
    "private:supplement": 20,
    "parameters": 57,
    "columns": 16,
    "typed": 44,
}
for name, digest in index["pins"].items():
    assert hashlib.sha256((R / name).read_bytes()).hexdigest() == digest, name
assert not any(k == "pandas" or k.startswith("open_building_analytics") for k in sys.modules)
with psycopg.connect(DSN) as db:
    assert db.info.server_version == 170012
    db.rollback()
OUT.write_text(json.dumps(rows, indent=2) + "\n")
print(dict(Counter(r["lane"] for r in rows)), "PASS outside checkout")
