"""Predeclare literal admission fixtures and independent rational SI conversion controls."""

from copy import deepcopy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from draft_schemas import PROFILE, ROLES, RULE, dump  # noqa: E402

PRIVATE = (
    HERE.parents[2] / "docs/evidence/chw1-private-native-20261216/_generated/source-observations"
)


def binding(canonical=False):
    return {
        "hardwareRef": "synthetic-qualified-water-loop",
        "sourceEquipmentId": "CHW-HAND",
        "physicalQualification": {
            "qualificationKind": "synthetic-hand-fixture",
            "siteRef": "CHW-hand-source",
            "analysisBoundaryRef": "one-declared-chilled-water-loop",
            "temperatureStationEvidence": "declared-supply-leaving-and-return-entering-same-loop",
            "waterCircuitEvidence": "same-explicit-chilled-water-boundary-no-port-inference",
            "resolvedProofProvenance": "literal-independent-hand-operating-status-no-model-inference",
        },
        "roles": {
            role: {"column": role, "unit": units[2 if canonical else 1]}
            for role, units in ROLES.items()
        },
    }


def request(source_id="fault", canonical=False):
    source = json.loads((PRIVATE / source_id / "frozen-input-and-expectation.json").read_bytes())[
        "request"
    ]
    value = {
        "profileId": PROFILE,
        "ruleId": RULE,
        "adapter": "bound-series-v1",
        "units": "canonical-si-v1" if canonical else "source-units-v1",
        "binding": binding(canonical),
        "parameterization": {
            "adapter": "source-tuner-v1",
            "pollSeconds": source["pollSeconds"],
            "overrides": source["sourceTunerOverrides"],
        },
        "timestampUtc": [row["timestamp_utc"] for row in source["rows"]],
        "columns": {role: [row[role] for row in source["rows"]] for role in ROLES},
    }
    if canonical:
        # Declared literals, not conversion/evaluation of original candidate data.
        assert set(value["columns"]["supply_chilled_water_temperature"]) == {6}
        assert set(value["columns"]["return_chilled_water_temperature"]) == {
            7 if source_id == "fault" else 10
        }
        value["columns"]["supply_chilled_water_temperature"] = [279.15] * len(source["rows"])
        value["columns"]["return_chilled_water_temperature"] = [
            280.15 if source_id == "fault" else 283.15
        ] * len(source["rows"])
        assert all(
            v is None
            for role in ["chiller_electric_power", "chilled_water_volume_flow_rate"]
            for v in value["columns"][role]
        )
    return value


def freeze_admission():
    records = []
    base = request()

    def case(name, value, code=None, path="", projection=None):
        raw = value if isinstance(value, bytes) else json.dumps(value, ensure_ascii=False).encode()
        if projection is not None:
            oracle = PRIVATE / projection / "actual-original-source.json"
            projection = {
                "originalCaseId": projection,
                "originalSourceMemberSha256": hashlib.sha256(oracle.read_bytes()).hexdigest(),
                "scope": "Complete original aggregate only; outer metadata declared separately",
            }
        expected = {
            "scope": "Frozen proposal before public execution",
            "comparison": "code/path only; no message-byte claim",
            "error": None if code is None else {"code": code, "path": path},
            "acceptanceOnly": code is None and projection is None,
            "sourceOracleProjection": projection,
        }
        folder = HERE / "_generated/public-controls" / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "request.bin").write_bytes(raw)
        dump(folder / "expected.json", expected)
        records.append(
            {
                "id": name,
                "requestSha256": hashlib.sha256(raw).hexdigest(),
                "expectedSha256": hashlib.sha256(
                    (folder / "expected.json").read_bytes()
                ).hexdigest(),
            }
        )

    case("source-bound-fault", base, projection="fault")
    for name in ["fault", "healthy"]:
        case("canonical-literal-" + name, request(name, canonical=True), projection=name)
    for field in ["profileId", "ruleId"]:
        value = deepcopy(base)
        value[field] = "other"
        case("wrong-" + field, value, "request_identity", "/" + field)
    for name, raw in [
        ("invalid-utf8", b"\xff"),
        ("named-nan", b'{"x":NaN}'),
        ("escaped-lone-surrogate", b'{"x":"\\ud800"}'),
        ("duplicate-root", b'{"a":0,"a":1}'),
        ("escaped-duplicate", b'{"x":{"a":0,"\\u0061":1}}'),
    ]:
        case(name, raw, "strict_json")
    for name, key, replacement, path in [
        ("source-identity-nul", "sourceEquipmentId", "\0", "/binding/sourceEquipmentId"),
        ("hardware-unicode-blank", "hardwareRef", "\u3000", "/binding/hardwareRef"),
    ]:
        value = deepcopy(base)
        value["binding"][key] = replacement
        case(name, value, "binding", path)
    value = deepcopy(base)
    value["binding"]["physicalQualification"]["siteRef"] = "provenance\0retained"
    case("provenance-nul-retained", value, projection="fault")
    value = deepcopy(base)
    value["binding"]["roles"]["chiller_electric_power"]["unit"] = "W"
    case("source-unit-mismatch", value, "binding", "/binding/roles/chiller_electric_power/unit")
    value = deepcopy(base)
    value["timestampUtc"][1] = value["timestampUtc"][0]
    case("duplicate-bound-clock", value, "timestamp", "/timestampUtc/1")
    value = deepcopy(base)
    value["timestampUtc"].reverse()
    case("unsorted-bound-clock", value, "timestamp", "/timestampUtc/1")
    value = deepcopy(base)
    del value["columns"]["return_chilled_water_temperature"]
    case("missing-public-column-not-source42703", value, "columns", "/columns")
    for name, cell in [
        ("boolean-cell", True),
        ("private-number-object", {"$serde_json::private::Number": "6"}),
    ]:
        value = deepcopy(base)
        value["columns"]["supply_chilled_water_temperature"][0] = cell
        case(name, value, "numeric_cell", "/columns/supply_chilled_water_temperature/0")
    value = deepcopy(base)
    value["binding"]["roles"]["pump_operating_status"]["column"] = None
    case("unbound-nonnull-cell", value, "columns", "/columns/pump_operating_status/0")
    value = deepcopy(base)
    value["parameterization"]["overrides"] = {
        "require_operational_gate": "SENTINEL",
        "require_run_proof": 0,
    }
    raw = json.dumps(value).encode().replace(b'"SENTINEL"', b"1e400")
    case("ignored-legacy-huge-finite-lexeme", raw)
    case("ignored-legacy-named-nan", raw.replace(b"1e400", b"NaN"), "strict_json")
    for count, code in [(93, None), (94, "strict_json")]:
        # Root1+parameterization1+overrides1, plus93 arrays gives96 containers.
        nested = b"[" * count + b'"braces{}quoted\\"[]"' + b"]" * count
        case(
            "ignored-legacy-depth" + str(count + 3),
            json.dumps(value).encode().replace(b'"SENTINEL"', nested),
            code,
        )
    value = deepcopy(base)
    value["binding"]["hardwareRef"] = "\x1c"
    case("hardware-c0-nonblank", value, projection="fault")
    for name, overrides, first in [
        (
            "invalid-new-survives-valid-old",
            {"require_operational_gate": 0, "require_run_proof": {}},
            "require_run_proof",
        ),
        ("invalid-min-first", {"min_dt": None, "confirm_min": None}, "min_dt"),
        ("invalid-confirm-first", {"confirm_min": None, "min_dt": None}, "confirm_min"),
    ]:
        value = deepcopy(base)
        value["parameterization"]["overrides"] = overrides
        case(name, value, "source_parameters", "/parameterization/overrides/" + first)
    value = deepcopy(base)
    value["columns"]["supply_chilled_water_temperature"][0] = "SENTINEL"
    case(
        "consumed-overflow-lexeme",
        json.dumps(value).encode().replace(b'"SENTINEL"', b"1e400"),
        "numeric_cell",
        "/columns/supply_chilled_water_temperature/0",
    )
    dump(
        HERE / "_generated/public-controls-index.json",
        {
            "status": "FROZEN BEFORE PUBLIC EXECUTION",
            "assumedPhysicalProfile": "positive reviewed fixture, NOT current production",
            "records": records,
            "prePayloadControls": [
                {
                    "id": "unavailable-before-bad-selector-and-poison",
                    "expectedCode": "profile_unavailable",
                    "payloadOperations": 0,
                },
                {
                    "id": "available-bad-selector-before-poison",
                    "expectedCode": "rule_identity",
                    "payloadOperations": 0,
                },
                {
                    "id": "missing-installed-bundle-under-checkout",
                    "expectedCode": "profile_unavailable",
                    "payloadOperations": 0,
                },
            ],
        },
    )


def round_binary64(value):
    """Independent exact rational IEEE nearest-even oracle, no native float operation."""
    negative = value < 0
    value = abs(value)
    if not value:
        return 0
    n, d = value.numerator, value.denominator
    exponent = n.bit_length() - d.bit_length()
    below = n < d << exponent if exponent >= 0 else n << -exponent < d
    exponent -= below
    shift = 1074 if exponent < -1022 else 52 - exponent
    scaled = value * 2**shift if shift >= 0 else value / 2**-shift
    q, r = divmod(scaled.numerator, scaled.denominator)
    q += 2 * r > scaled.denominator or (2 * r == scaled.denominator and q % 2)
    if exponent < -1022:
        bits = q
    else:
        if q == 2**53:
            exponent += 1
            q >>= 1
        bits = (0x7FF << 52) if exponent > 1023 else ((exponent + 1023) << 52) | (q - 2**52)
    return (int(negative) << 63) | bits


def freeze_conversion():
    records = []
    literals = [
        ("kelvin-origin", "273.15", "temperature"),
        ("kelvin-six", "279.15", "temperature"),
        ("kelvin-seven", "280.15", "temperature"),
        ("kelvin-ten", "283.15", "temperature"),
        ("exact-flow-binary-fraction", "0.0009765625", "flow"),
        ("power-threshold", "500", "power"),
        ("power-one-kw", "1000", "power"),
        ("power-minsub-underflow", "5e-324", "power"),
        ("power-negative-minsub-underflow", "-5e-324", "power"),
        ("flow-overflow", "1.7976931348623157e308", "flow"),
        ("flow-threshold-decimal-route", "0.0000630902", "flow"),
    ]
    for name, text, operation in literals:
        value = float(text)
        exact = Fraction(*value.as_integer_ratio())
        if operation == "temperature":
            result = exact - Fraction(*float("273.15").as_integer_ratio())
        elif operation == "flow":
            result = exact * 1000
        else:
            result = exact / 1000
        bits = round_binary64(result)
        records.append(
            {
                "id": name,
                "inputDecimal": text,
                "inputBinary64Hex": struct.pack(">d", value).hex(),
                "operation": operation,
                "exactPreRoundingRational": [str(result.numerator), str(result.denominator)],
                "expectedSourceBinary64Hex": f"{bits:016x}",
                "expectedError": "unit_conversion"
                if bits & (0x7FF << 52) == (0x7FF << 52)
                else None,
            }
        )
    records.append(
        {
            "id": "source-unit-negativezero-passthrough",
            "inputBinary64Hex": "8000000000000000",
            "operation": "source-units-v1 identity",
            "expectedSourceBinary64Hex": "8000000000000000",
            "expectedError": None,
        }
    )
    dump(
        HERE / "_generated/conversion-hand.json",
        {
            "status": "FROZEN BEFORE PUBLIC CONVERSION EXECUTION",
            "method": "Exact input binary64 ratios and independent integer nearest-even rounding; no FDD/native primitive",
            "records": records,
        },
    )


if __name__ == "__main__":
    freeze_admission()
    freeze_conversion()
