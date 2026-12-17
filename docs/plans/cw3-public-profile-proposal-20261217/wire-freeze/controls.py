"""Predeclare public transport/admission controls; never call an implementation."""

from pathlib import Path
from datetime import datetime, timezone
import copy
import hashlib
import json

OUT = Path(__file__).parent / "_generated"
PROFILE = "openfdd-condenser-water-postgres-16b34032-v1"
BASE = json.loads((OUT / "source-wire/cw-apr-1/healthy/request.json").read_bytes())
controls = []


def add(identity, request, code=None, path="", scope="public code/path/order only"):
    raw = (json.dumps(request, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    folder = OUT / "admission" / identity
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "request.json").write_bytes(raw)
    controls.append(
        {
            "id": identity,
            "request": str((folder / "request.json").relative_to(OUT)),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "expected": {"code": code, "path": path} if code else {"admitted": True},
            "comparisonScope": scope,
        }
    )


def edit(identity, update, code=None, path=""):
    request = copy.deepcopy(BASE)
    update(request)
    add(identity, request, code, path)


def raw_control(identity, raw):
    folder = OUT / "admission" / identity
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "request.bin").write_bytes(raw)
    controls.append(
        {
            "id": identity,
            "request": str((folder / "request.bin").relative_to(OUT)),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "expected": {"code": "strict_json", "path": ""},
            "comparisonScope": "raw-byte transport refusal, not scientific output",
        }
    )


add("original-healthy-wire-admitted", BASE)
edit(
    "foreign-profile",
    lambda r: r.update(profileId="foreign-profile"),
    "request_identity",
    "/profileId",
)
edit(
    "foreign-payload-rule",
    lambda r: r.update(ruleId="openfdd.chw-1"),
    "request_identity",
    "/ruleId",
)
edit("unknown-units", lambda r: r.update(units="percent-guessed"), "request_shape", "/units")
edit("unknown-adapter", lambda r: r.update(adapter="sample-fault"), "request_shape", "/adapter")
edit("extra-root-field", lambda r: r.update(state=1), "request_shape", "/state")
edit(
    "missing-physical-qualification",
    lambda r: r["bindings"][0].pop("physicalQualification"),
    "binding",
    "/bindings/0/physicalQualification",
)
edit(
    "blank-hardware",
    lambda r: r["bindings"][0].update(hardwareRef="\u2003"),
    "binding",
    "/bindings/0/hardwareRef",
)
edit(
    "nul-source-key",
    lambda r: r["bindings"][0].update(sourceEquipmentId="x\0y"),
    "binding",
    "/bindings/0/sourceEquipmentId",
)
edit(
    "duplicate-source-binding",
    lambda r: r["bindings"].append(copy.deepcopy(r["bindings"][0])),
    "binding",
    "/bindings/1/sourceEquipmentId",
)
edit(
    "unqualified-row-key",
    lambda r: r["rows"][0].update(equipment_id="unqualified"),
    "binding",
    "/rows/0/equipment_id",
)
edit(
    "wrong-temperature-unit",
    lambda r: r["bindings"][0]["roles"]["supply_condenser_water_temperature"].update(unit="K"),
    "binding",
    "/bindings/0/roles/supply_condenser_water_temperature/unit",
)
edit(
    "numeric-boolean",
    lambda r: r["rows"][0].update(supply_condenser_water_temperature=True),
    "numeric_cell",
    "/rows/0/supply_condenser_water_temperature",
)
edit(
    "numeric-string",
    lambda r: r["rows"][0].update(supply_condenser_water_temperature="30"),
    "numeric_cell",
    "/rows/0/supply_condenser_water_temperature",
)
edit(
    "numeric-object",
    lambda r: r["rows"][0].update(supply_condenser_water_temperature={}),
    "numeric_cell",
    "/rows/0/supply_condenser_water_temperature",
)
edit(
    "private-number-marker",
    lambda r: r["rows"][0].update(
        supply_condenser_water_temperature={"$serde_json::private::Number": "30"}
    ),
    "numeric_cell",
    "/rows/0/supply_condenser_water_temperature",
)
edit(
    "duplicate-clock",
    lambda r: r["rows"][1].update(timestamp_utc=r["rows"][0]["timestamp_utc"]),
    "timestamp",
    "/rows/1/timestamp_utc",
)
edit(
    "invalid-clock",
    lambda r: r["rows"][0].update(timestamp_utc="1900-02-29T00:00:00Z"),
    "timestamp",
    "/rows/0/timestamp_utc",
)
edit(
    "unknown-tuner",
    lambda r: r["parameterization"]["overrides"].update(uncommissioned=1),
    "parameters",
    "/parameterization/overrides/uncommissioned",
)
edit(
    "retired-tuner",
    lambda r: r["parameterization"]["overrides"].update(tower_fan_hi=1),
    "parameters",
    "/parameterization/overrides/tower_fan_hi",
)
edit(
    "invalid-new-before-valid-old",
    lambda r: r["parameterization"]["overrides"].update(
        require_run_proof=True, require_operational_gate=1
    ),
    "parameters",
    "/parameterization/overrides/require_run_proof",
)
edit(
    "invalid-old-discarded",
    lambda r: r["parameterization"]["overrides"].update(
        require_operational_gate={"ignored": "not numeric"}, require_run_proof=1
    ),
)
# Explicit multi-error priorities are independent ABI choices, frozen before evaluator work.
edit(
    "binding-before-clock",
    lambda r: (r["bindings"][0].update(hardwareRef=""), r["rows"][0].update(timestamp_utc="bad")),
    "binding",
    "/bindings/0/hardwareRef",
)
edit(
    "clock-before-numeric",
    lambda r: r["rows"][0].update(timestamp_utc="bad", supply_condenser_water_temperature=True),
    "timestamp",
    "/rows/0/timestamp_utc",
)
edit(
    "numeric-before-tuner",
    lambda r: (
        r["rows"][0].update(supply_condenser_water_temperature=True),
        r["parameterization"]["overrides"].update(unknown=1),
    ),
    "numeric_cell",
    "/rows/0/supply_condenser_water_temperature",
)
for identity, values, key in [
    ("unknown-before-retired", {"unknown": 1, "tower_fan_hi": 1}, "tower_fan_hi"),
    ("first-unknown-tuner", {"first": 1, "second": 1}, "first"),
]:
    edit(
        identity,
        lambda r, v=values: r["parameterization"].update(overrides=v),
        "parameters",
        "/parameterization/overrides/" + key,
    )
raw_control("invalid-utf8", b'{"profileId":"\xff"}')
raw_control("decoded-duplicate-root", b'{"profileId":1,"profi\\u006ceId":2}')
raw_control("decoded-duplicate-tuner", b'{"parameterization":{"overrides":{"a":1,"\\u0061":2}}}')
raw_control("escaped-lone-surrogate", b'{"ignored":"\\ud800"}')
raw_control("named-nan", b'{"ignored":NaN}')
raw_control("named-infinity", b'{"ignored":Infinity}')
# Original syntactically valid huge-number alias is ignored only after strict decoding.
body = (
    json.dumps(BASE, separators=(",", ":"))
    .replace(
        '"overrides":{}', '"overrides":{"require_operational_gate":1e400,"require_run_proof":1}'
    )
    .encode()
)
folder = OUT / "admission/huge-discarded-alias"
folder.mkdir(parents=True, exist_ok=True)
(folder / "request.json").write_bytes(body)
controls.append(
    {
        "id": "huge-discarded-alias",
        "request": str((folder / "request.json").relative_to(OUT)),
        "sha256": hashlib.sha256(body).hexdigest(),
        "expected": {"admitted": True},
        "comparisonScope": "ordered alias admission only, no aggregate claim",
    }
)
for depth in (95, 96, 97):
    value = 0
    for _ in range(depth - 3):
        value = [value]
    request = copy.deepcopy(BASE)
    request["parameterization"]["overrides"] = {
        "require_operational_gate": value,
        "require_run_proof": 1,
    }
    add("ignored-alias-depth-" + str(depth), request, "strict_json" if depth == 97 else None)
quoted = copy.deepcopy(BASE)
quoted["bindings"][0]["physicalQualification"]["waterStationEvidence"] = (
    "{" * 1000 + '\\"' + "]" * 1000
)
add("quoted-braces-not-containers", quoted)
preaccess = [
    {
        "id": "default-nim-bad-selector-poison",
        "physical": "NIM",
        "selector": "foreign",
        "payload": "poison accessor",
        "expected": {"code": "profile_unavailable", "path": ""},
        "payloadTouches": 0,
    },
    {
        "id": "qualified-bad-selector-poison",
        "physical": "actual qualified fixture required later",
        "selector": "foreign",
        "payload": "poison accessor",
        "expected": {"code": "rule_identity", "path": "/ruleId"},
        "payloadTouches": 0,
    },
    {
        "id": "malformed-physical-valid-selector-poison",
        "physical": "malformed exact authority/card",
        "selector": "openfdd.cw-apr-1",
        "payload": "poison accessor",
        "expected": {"code": "profile_unavailable", "path": ""},
        "payloadTouches": 0,
    },
]
# Exact independent Gregorian/integer expectations; these are primitive acceptance, not source-query replay.
clocks = []
for token, tick in [
    ("0001-01-01T00:00:00Z", "-62135596800000000"),
    ("1969-12-31T23:59:59.999999Z", "-1"),
    ("1970-01-01T00:00:00+00:00", "0"),
    ("1970-01-01T00:00:00.000001Z", "1"),
    ("1970-01-01T00:00:00.0000010Z", "1"),
    ("2000-02-29T00:00:00Z", "951782400000000"),
    ("9999-12-31T23:59:59.999999Z", "253402300799999999"),
]:
    # Python fromisoformat ignores beyond6 zeros, exactly as these declared representable tokens require.
    delta = datetime.fromisoformat(token.replace("Z", "+00:00")) - datetime(
        1970, 1, 1, tzinfo=timezone.utc
    )
    assert str((delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds) == tick
    clocks.append(
        {
            "token": token,
            "expectedMicroseconds": tick,
            "scope": "primitive; no aggregate output inferred",
        }
    )
for token, narrowing in [
    ("0000-01-01T00:00:00Z", "no year zero"),
    ("10000-01-01T00:00:00Z", "deliberate four-digit wire range, source PG supports wider"),
    ("1900-02-29T00:00:00Z", "Gregorian1900notleap"),
    ("2000-01-01T00:00:00+01:00", "explicit UTC only; source offset grammar broader"),
    ("1970-01-01T00:00:00.0000001Z", "non-microsecond fraction not rounded"),
    ("2016-12-31T23:59:60Z", "explicit no leap-second normalization"),
    ("infinity", "source special timestamp deliberately outside finite commissioned wire"),
]:
    clocks.append(
        {
            "token": token,
            "expected": {"code": "timestamp", "path": "/rows/0/timestamp_utc"},
            "basis": narrowing,
        }
    )
csv = [
    {"id": "null-key", "decodedCell": "null", "expectedSourceKey": None},
    {"id": "empty-key", "decodedCell": '""', "expectedSourceKey": ""},
    {"id": "literal-null-key", "decodedCell": '"null"', "expectedSourceKey": "null"},
    {"id": "literal-backslash-N-key", "decodedCell": '"\\\\N"', "expectedSourceKey": "\\N"},
    {"id": "unicode-key", "decodedCell": '"\\ud83d\\ude80"', "expectedSourceKey": "🚀"},
    {
        "id": "number-key-refusal",
        "decodedCell": "1",
        "expected": {"code": "csv_cell", "path": "/csv/rows/0/sourceEquipmentKey"},
    },
    {
        "id": "numeric-text-refusal",
        "decodedCell": '"1"',
        "numericColumn": True,
        "expected": {"code": "csv_cell", "path": "/csv/rows/0/supply_condenser_water_temperature"},
    },
    {
        "id": "mapping-escaped-duplicate-before-missing-csv",
        "mappingRaw": '{"columns":{"x":1,"\\u0078":2}}',
        "csvPath": "owned-does-not-exist.csv",
        "expected": {"code": "mapping_json", "path": ""},
        "csvTouches": 0,
    },
]
for row in csv:
    if "expectedSourceKey" in row:
        assert json.loads(row["decodedCell"]) == row["expectedSourceKey"]
for name, value in [
    ("admission-controls.json", controls),
    ("preaccess-controls.json", preaccess),
    ("clock-primitive-controls.json", clocks),
    ("csv-encoding-controls.json", csv),
]:
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
print(
    json.dumps(
        {
            "admission": len(controls),
            "preaccess": len(preaccess),
            "clockPrimitive": len(clocks),
            "csvEncoding": len(csv),
            "scope": "predeclared mechanics only, no detector/source query execution",
        }
    )
)
