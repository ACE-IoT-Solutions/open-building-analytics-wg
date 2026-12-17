"""Freeze public-wire proposals from original source bodies only. No detector imports/calls."""

from pathlib import Path
from datetime import datetime, timedelta, timezone
from fractions import Fraction
import hashlib
import json
import struct
import tarfile

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).parent / "_generated"
SOURCE = ROOT / "docs/evidence/cw3-source-intake-20261216"
PRIVATE = ROOT / "docs/evidence/cw3-private-native-20261216/_generated"
PROFILE = "openfdd-condenser-water-postgres-16b34032-v1"
ROLES = [
    "supply_condenser_water_temperature",
    "weather_service_air_wet_bulb_temperature",
    "cooling_tower_fan_command",
    "pump_operating_status",
    "chiller_operating_status",
    "chilled_water_volume_flow_rate",
    "chilled_water_pump_command",
    "operating_status",
]
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


class Number(str):
    pass


def load(raw):
    return json.loads(raw, parse_int=Number, parse_float=Number)


def wire(value):
    if isinstance(value, Number):
        return str(value)
    if isinstance(value, dict):
        return "{" + ",".join(json.dumps(k) + ":" + wire(v) for k, v in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ",".join(wire(v) for v in value) + "]"
    return json.dumps(value, ensure_ascii=False)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(folder, name, value):
    folder.mkdir(parents=True, exist_ok=True)
    raw = (wire(value) + "\n").encode()
    (folder / name).write_bytes(raw)
    return {"path": str((folder / name).relative_to(OUT)), "sha256": sha(raw), "bytes": len(raw)}


def stamp(seconds):
    # Original frozen source rows use exact integer seconds; no epoch float conversion.
    return (EPOCH + timedelta(seconds=int(seconds))).isoformat(timespec="microseconds")


def key(source):
    return source is not None, source or ""


def project(hand, observed):
    identity = hand["ruleId"]
    selected = "openfdd." + identity.lower()
    source_keys = sorted({r["equipment_id"] for r in hand["request"]["rows"]}, key=key)
    bindings = []
    for i, source in enumerate(source_keys):
        bindings.append(
            {
                "hardwareRef": f"cw3-public-hand-{identity.lower()}-{hand['id']}-{i}",
                "sourceEquipmentId": source,
                "physicalQualification": {
                    "qualificationKind": "synthetic-hand-fixture",
                    "siteRef": "independent-cw3-original-source-hand",
                    "analysisBoundaryRef": f"declared-{identity.lower()}-{hand['id']}-{i}",
                    "waterStationEvidence": "literal hand analysis station; no tower/chiller port inferred",
                    "wetBulbSourceEvidence": "literal independent hand wet bulb; no weather station field claim",
                    "proofOwnershipEvidence": "literal hand proof cells; no feeder or topology inference",
                },
                "roles": {
                    role: {"column": role, "unit": "DEG_C" if j < 2 else "L/s" if j == 5 else "1"}
                    for j, role in enumerate(ROLES)
                },
            }
        )
    rows = []
    for row in hand["request"]["rows"]:
        assert set(row["values"]) == set(ROLES)
        rows.append(
            {
                "equipment_id": row["equipment_id"],
                "timestamp_utc": stamp(row["seconds"]),
                **row["values"],
            }
        )
    request = {
        "profileId": PROFILE,
        "ruleId": selected,
        "adapter": "source-history-v1",
        "units": "source-units-v1",
        "bindings": bindings,
        "parameterization": {
            "adapter": "source-tuner-v1",
            "pollSeconds": hand["request"]["pollSeconds"],
            "overrides": hand["request"]["sourceTunerOverrides"],
        },
        "rows": rows,
    }
    if observed["sqlstate"] is not None:
        assert observed["sqlstate"] == "22003"
        expected = {
            "profileId": PROFILE,
            "ruleId": selected,
            "error": {"code": "source_execution_error", "path": "", "sqlState": "22003"},
        }
        comparison = (
            "exact outer/code/path/SQLSTATE; public message nonempty, not original PG prose"
        )
    else:
        hardware = {b["sourceEquipmentId"]: b["hardwareRef"] for b in bindings}
        expected = {
            "profileId": PROFILE,
            "ruleId": selected,
            "groups": [
                {
                    "equipmentId": hardware[r["equipment_id"]],
                    "sourceEquipmentId": r["equipment_id"],
                    "aggregate": r,
                }
                for r in sorted(observed["rows"], key=lambda r: key(r["equipment_id"]))
            ],
        }
        comparison = "full exact successful envelope, original NUMERIC text/null and group identity"
    return request, expected, comparison


hand_index = json.loads((SOURCE / "hand-index.json").read_bytes())["records"]
source_index = {
    (r["ruleId"], r["id"]): r
    for r in json.loads((SOURCE / "_generated/source-observations/index.json").read_bytes())[
        "records"
    ]
}
records = []
for r in hand_index:
    original = (SOURCE / r["path"]).read_bytes()
    observed_pin = source_index[r["ruleId"], r["id"]]
    observed_raw = (SOURCE / observed_pin["path"]).read_bytes()
    assert sha(original) == r["sha256"] and sha(observed_raw) == observed_pin["sha256"]
    records.append(
        {
            "epoch": "original-first68",
            "hand": load(original),
            "observed": load(observed_raw),
            "originalHand": {
                "path": str((SOURCE / r["path"]).relative_to(ROOT)),
                "sha256": sha(original),
            },
            "originalSource": {
                "path": str((SOURCE / observed_pin["path"]).relative_to(ROOT)),
                "sha256": sha(observed_raw),
            },
        }
    )
archive = PRIVATE / "boundary-proof.tar.gz"
with tarfile.open(archive) as tar:
    regular = {m.name: m for m in tar if m.isfile()}
    for name in sorted(regular):
        if not name.endswith("/frozen-input-and-hand.json"):
            continue
        original = tar.extractfile(regular[name]).read()
        source_name = name.rsplit("/", 1)[0] + "/actual-original-source.json"
        observed = tar.extractfile(regular[source_name]).read()
        records.append(
            {
                "epoch": "later-fan4" if "fan-overflow" in name else "later-unicode1",
                "hand": load(original),
                "observed": load(observed),
                "originalHand": {
                    "archive": str(archive.relative_to(ROOT)),
                    "archiveSha256": sha(archive.read_bytes()),
                    "member": name,
                    "sha256": sha(original),
                },
                "originalSource": {
                    "archive": str(archive.relative_to(ROOT)),
                    "archiveSha256": sha(archive.read_bytes()),
                    "member": source_name,
                    "sha256": sha(observed),
                },
            }
        )
assert len(records) == 73
ledger = []
for record in records:
    hand = record["hand"]
    request, expected, scope = project(hand, record["observed"])
    folder = OUT / "source-wire" / hand["ruleId"].lower() / hand["id"]
    ledger.append(
        {
            "ruleId": hand["ruleId"],
            "id": hand["id"],
            "kind": hand["kind"],
            "epoch": record["epoch"],
            "originalHand": record["originalHand"],
            "originalSource": record["originalSource"],
            "request": save(folder, "request.json", request),
            "expected": save(folder, "expected.json", expected),
            "comparison": scope,
        }
    )
assert len({(r["ruleId"], r["id"]) for r in ledger}) == 73
save(OUT, "source-wire-ledger.json", ledger)


# Binary64/SI primitives are independent arithmetic expectations, not aggregate outputs.
def bits(value):
    return struct.pack(">d", value).hex()


small = float.fromhex("0x0.0000000000001p-1022")
center = float("273.15")
center_bits = struct.unpack(">Q", struct.pack(">d", center))[0]
below = struct.unpack(">d", struct.pack(">Q", center_bits - 1))[0]
above = struct.unpack(">d", struct.pack(">Q", center_bits + 1))[0]
conversion = []
for name, value, operation, expected, basis in [
    (
        "kelvin-same-offset",
        center,
        "subtract273.15",
        0.0,
        "identical finite operands subtract to +0",
    ),
    (
        "kelvin-one-ulp-below",
        below,
        "subtract273.15",
        -float(Fraction(1, 2**44)),
        "exact neighboring binary64 difference by Sterbenz",
    ),
    (
        "kelvin-one-ulp-above",
        above,
        "subtract273.15",
        float(Fraction(1, 2**44)),
        "exact neighboring binary64 difference by Sterbenz",
    ),
    ("kelvin-zero", 0.0, "subtract273.15", -center, "zero minus finite binary64 constant"),
    (
        "kelvin-smallest-positive",
        small,
        "subtract273.15",
        -center,
        "minsubnormal is far below half ULP at273.15",
    ),
    ("flow-positive-zero", 0.0, "multiply1000", 0.0, "IEEE signed zero product"),
    ("flow-negative-zero", -0.0, "multiply1000", -0.0, "IEEE signed zero product"),
    (
        "flow-smallest-positive",
        small,
        "multiply1000",
        float.fromhex("0x0.00000000003e8p-1022"),
        "1000 exact minsubnormal units",
    ),
    (
        "flow-smallest-negative",
        -small,
        "multiply1000",
        -float.fromhex("0x0.00000000003e8p-1022"),
        "negative1000 exact minsubnormal units",
    ),
    (
        "flow-one-litre",
        0.001,
        "multiply1000",
        1.0,
        "exact rational binary64 input times1000 rounds to1",
    ),
]:
    # These operations are stdlib arithmetic only; no native/input adapter is imported.
    actual = value - center if operation == "subtract273.15" else value * 1000
    assert bits(actual) == bits(expected), name
    conversion.append(
        {
            "id": name,
            "inputBits": bits(value),
            "operation": operation,
            "expectedBits": bits(expected),
            "basis": basis,
            "scope": "primitive only, no aggregate inference",
        }
    )
conversion.append(
    {
        "id": "flow-overflow",
        "inputBits": bits(float.fromhex("0x1.fffffffffffffp+1023")),
        "operation": "multiply1000",
        "expected": {"code": "conversion", "path": "/rows/0/chilled_water_volume_flow_rate"},
        "basis": "positive exact rational product exceeds binary64 maximum; adapter refusal, not source SQLSTATE",
    }
)
conversion.append(
    {
        "id": "source-minus-zero",
        "inputBits": bits(-0.0),
        "operation": "identity",
        "expectedBits": bits(-0.0),
        "basis": "source-units adapter must preserve signed zero",
        "scope": "primitive only",
    }
)
assert len(conversion) == 12
save(OUT, "si-primitive-controls.json", conversion)
summary = {
    "scope": "independent literal public proposal; no candidate/upstream evaluator calls",
    "originalFirstEpoch": 68,
    "laterFanEpoch": 4,
    "laterUnicodeEpoch": 1,
    "newScientificGoldens": 0,
    "wireProjectionCases": 73,
    "siPrimitiveControls": 12,
    "physicalLedger": "each proposed request explicitly declares independent synthetic hardware/boundary and all8 source columns; no station or feeder inferred",
    "sourceErrorComparison": "code/path/SQLSTATE only; no byte-equal explanatory message claim",
}
save(OUT, "summary.json", summary)
print(wire(summary))
