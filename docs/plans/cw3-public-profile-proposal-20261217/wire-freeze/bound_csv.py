"""Additional literal bound/CSV proposal, using only original healthy/empty source references."""

from pathlib import Path
import copy
import csv
import hashlib
import io
import json

OUT = Path(__file__).parent / "_generated"
base = json.loads((OUT / "source-wire/cw-apr-1/healthy/request.json").read_bytes())
expected = json.loads((OUT / "source-wire/cw-apr-1/healthy/expected.json").read_bytes())
roles = list(base["bindings"][0]["roles"])
bound = {key: base[key] for key in ["profileId", "ruleId", "units", "parameterization"]}
bound.update(
    adapter="bound-series-v1",
    binding=base["bindings"][0],
    timestampUtc=[r["timestamp_utc"] for r in base["rows"]],
    columns={role: [r[role] for r in base["rows"]] for role in roles},
)
ledger = []


def save(identity, request, expectation, scope):
    folder = OUT / "bound" / identity
    folder.mkdir(parents=True, exist_ok=True)
    body = (json.dumps(request, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    (folder / "request.json").write_bytes(body)
    ledger.append(
        {
            "id": identity,
            "request": str((folder / "request.json").relative_to(OUT)),
            "sha256": hashlib.sha256(body).hexdigest(),
            "expected": expectation,
            "scope": scope,
            "sourceReference": "source-wire/cw-apr-1/healthy/expected.json",
        }
    )


success = {
    "profileId": base["profileId"],
    "ruleId": base["ruleId"],
    "equipmentId": expected["groups"][0]["equipmentId"],
    "sourceEquipmentId": expected["groups"][0]["sourceEquipmentId"],
    "aggregate": expected["groups"][0]["aggregate"],
}
save(
    "healthy-bound-full",
    bound,
    success,
    "full bound wrapper of original healthy aggregate, no new science",
)
empty = copy.deepcopy(bound)
empty["timestampUtc"] = []
empty["columns"] = {role: [] for role in roles}
empty_result = {**success, "aggregate": None}
save(
    "empty-bound-full",
    empty,
    empty_result,
    "source empty has no group; one explicit physical bound wrapper, no zero aggregate fabricated",
)
ledger[-1]["sourceReference"] = "source-wire/cw-apr-1/empty/expected.json"
for identity, update, code, path in [
    ("reverse-clock", lambda r: r["timestampUtc"].reverse(), "timestamp", "/timestampUtc/1"),
    (
        "duplicate-clock",
        lambda r: r["timestampUtc"].__setitem__(1, r["timestampUtc"][0]),
        "timestamp",
        "/timestampUtc/1",
    ),
    (
        "unequal-column",
        lambda r: r["columns"]["supply_condenser_water_temperature"].pop(),
        "columns",
        "/columns/supply_condenser_water_temperature",
    ),
    (
        "missing-required-binding",
        lambda r: r["binding"]["roles"].__setitem__("supply_condenser_water_temperature", None),
        "binding",
        "/binding/roles/supply_condenser_water_temperature",
    ),
    (
        "unbound-nonnull-proof",
        lambda r: r["binding"]["roles"].__setitem__("pump_operating_status", None),
        "columns",
        "/columns/pump_operating_status/0",
    ),
]:
    request = copy.deepcopy(bound)
    update(request)
    save(
        identity,
        request,
        {"code": code, "path": path},
        "code/path only; no aggregate output assertion",
    )
request = copy.deepcopy(bound)
request["binding"]["roles"]["chiller_operating_status"] = None
assert all(x is None for x in request["columns"]["chiller_operating_status"])
save(
    "optional-explicit-unbound-null",
    request,
    {"admitted": True},
    "explicit optional NULL binding and allNULL column, admission only",
)
(OUT / "bound-controls.json").write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n")
# CSV evidence explicitly fixes the encoding before ingress implementation.
for adapter in ["source-history-v1", "bound-series-v1"]:
    folder = OUT / "csv-files" / adapter
    folder.mkdir(parents=True, exist_ok=True)
    headers = (["sourceEquipmentKey"] if adapter == "source-history-v1" else []) + [
        "timestampUtc",
        *roles,
    ]
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(headers)
    for row in base["rows"]:
        cells = (
            [json.dumps(row["equipment_id"], ensure_ascii=False)]
            if adapter == "source-history-v1"
            else []
        )
        cells += [
            row["timestamp_utc"],
            *(json.dumps(row[role], ensure_ascii=False) for role in roles),
        ]
        writer.writerow(cells)
    raw = stream.getvalue().encode()
    (folder / "history.csv").write_bytes(raw)
    assert list(csv.reader(io.StringIO(raw.decode())))[0] == headers
    mapping = {key: base[key] for key in ["profileId", "ruleId", "units", "parameterization"]}
    mapping["adapter"] = adapter
    if adapter == "source-history-v1":
        mapping["bindings"] = base["bindings"]
    else:
        mapping["binding"] = bound["binding"]
    mapping["columns"] = {name: name for name in headers}
    (folder / "mapping.json").write_text(json.dumps(mapping, indent=2, ensure_ascii=False) + "\n")
    (folder / "expected.json").write_text(
        json.dumps(
            expected if adapter == "source-history-v1" else success, indent=2, ensure_ascii=False
        )
        + "\n"
    )
print(
    json.dumps(
        {
            "boundControls": len(ledger),
            "boundFullWrappers": 2,
            "csvLiteralHealthyRoutes": 2,
            "scope": "original-source projections/encoding assertions only; no CSV CLI/native or source evaluator",
        }
    )
)
