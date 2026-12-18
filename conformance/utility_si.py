"""Named PG aggregate Level1 with exact whole output; no series-Level2 claim."""

from pathlib import Path
from decimal import Decimal
import hashlib
import json
import pickle
import platform
import struct
import traceback
from typing import Any, cast

PROFILE = "oba-utility-si-pg17.12-v1"
MANIFEST = "spec/evaluation-profiles/_generated/utility-si-v1.json"
IDS = {"openfdd.util-interval": "UTIL-INTERVAL", "openfdd.util-monthly": "UTIL-MONTHLY"}


def checked(root, ref):
    path = Path(ref["path"])
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Unsafe utility profile reference")
    physical = root
    for part in path.parts:
        physical = physical / part
        if physical.is_symlink():
            raise ValueError("Utility reference cannot borrow an alias")
    data = physical.read_bytes()
    if hashlib.sha256(data).hexdigest() != ref["sha256"]:
        raise ValueError("Utility resource differs: " + str(path))
    return json.loads(data)


def membership(root):
    registry = json.loads((root / "spec/evaluation-profiles/registry.json").read_bytes())
    ref = registry["profiles"][PROFILE]
    if ref["path"] != MANIFEST:
        raise ValueError("Unexpected utility manifest")
    manifest = checked(root, ref)
    if (
        manifest["schemaVersion"] != "oba-utility-si-profile-membership-v1"
        or manifest["profileId"] != PROFILE
        or manifest["conformanceLevel"] != 1
    ):
        raise ValueError("Utility is aggregate Level1")
    keys = set()
    kinds = {key: set() for key in IDS}
    for item in manifest["cases"]:
        key = (item["ruleId"], item["caseId"])
        if item["ruleId"] not in IDS or key in keys:
            raise ValueError("Unknown/duplicate utility case")
        keys.add(key)
        kinds[item["ruleId"]].add(item["kind"])
        for field in ("case", "request", "expected", "expectedSQL"):
            checked(root, item[field])
    required = {"healthy", "fault", "boundary", "missing", "gap", "gate_off", "irregular"}
    if len(keys) != 14 or any(value != required for value in kinds.values()):
        raise ValueError("Utility membership differs")
    checked(root, manifest["sourcePreservation"])
    return manifest, ref


def capability(card, language, reference, root):
    canonical = card.get("id")
    child = card.get("implementations", {}).get(language, {}).get("profiles", {}).get(PROFILE)
    if canonical not in IDS or language != "sql" or type(child) is not dict:
        raise ValueError("Utility wrapper is not native Python arithmetic")
    path = "packages/sql/utility_si/rules/" + canonical.split(".")[-1] + ".sql"
    if (
        child["status"] not in {"implemented", "verified"}
        or child["path"] != path
        or child["membershipManifest"] != reference
    ):
        raise ValueError("Utility SQL profile unavailable")
    if (
        child["schemaVersion"] != "oba-profile-capability-v2"
        or child["profileId"] != PROFILE
        or child["outputContractId"] != "oba-utility-si-aggregate-v1"
        or child["authorityId"] != "oba-utility-si-independent-hand-20261218"
    ):
        raise ValueError("Utility profile semantic binding differs")
    if child["conformanceLevel"] != 1 or not (root / path).is_file():
        raise ValueError("Invalid utility capability")
    return child


def profile_digest(root, language):
    manifest, _ = membership(root)
    digest = hashlib.sha256(b"oba-utility-si-whole-typed-Level1-v1\0" + language.encode() + b"\0")
    names = {MANIFEST, "conformance/utility_si.py", manifest["sourcePreservation"]["path"]}
    for row in manifest["cases"]:
        names.update(row[field]["path"] for field in ("case", "request", "expected", "expectedSQL"))
        names.add("rules/openfdd/" + row["ruleId"].split(".")[-1] + "/card.yaml")
    for folder in (
        "spec/utility-si/v1",
        "packages/sql/utility_si",
        "packages/python/src/open_building_analytics/utility_si",
    ):
        names.update(
            str(p.relative_to(root))
            for p in (root / folder).rglob("*")
            if p.is_file()
            and "bundle" not in p.parts
            and "__pycache__" not in p.parts
            and p.suffix not in {".pyc", ".pyo"}
        )
    for name in sorted(names):
        digest.update(name.encode() + b"\0" + (root / name).read_bytes() + b"\0")
    return digest.hexdigest()


def differences(actual, expected, path=""):
    if type(actual) is not type(expected):
        return [path + ": type differs"]
    if type(expected) is float:
        return (
            []
            if struct.pack(">d", actual) == struct.pack(">d", expected)
            else [path + ": binary64 differs"]
        )
    if type(expected) is dict:
        if set(actual) != set(expected):
            return [path + ": fields differ"]
        return [e for k in expected for e in differences(actual[k], expected[k], path + "/" + k)]
    if type(expected) is list:
        if len(actual) != len(expected):
            return [path + ": length differs"]
        return [
            e
            for i, (a, b) in enumerate(zip(actual, expected, strict=True))
            for e in differences(a, b, path + "/" + str(i))
        ]
    return [] if actual == expected else [path + ": value differs"]


def run(root, language, *, socket, port, user, raw_out):
    if language != "sql" or socket is None or user is None or raw_out is None:
        raise ValueError("Utility SQL needs explicit owned socket/user/raw capture")
    manifest, reference = membership(root)
    if manifest["availability"] != "qualified":
        raise ValueError("Utility public qualification/admission pending")
    for canonical in IDS:
        card = json.loads(
            (root / ("rules/openfdd/" + canonical.split(".")[-1] + "/card.yaml")).read_bytes()
        )
        capability(card, language, reference, root)
    from open_building_analytics import __version__, evaluate_utility_si
    import psycopg
    from psycopg.types.numeric import FloatBinaryDumper

    current_folder = None
    selected_count = 0
    selected_queries = {
        hashlib.sha256(
            (root / ("packages/sql/utility_si/rules/" + name.split(".")[-1] + ".sql")).read_bytes()
        ).hexdigest()
        for name in IDS
    }

    def wire(value):
        if isinstance(value, Decimal):
            parts = value.as_tuple()
            return {
                "kind": "decimal",
                "text": str(value),
                "tuple": [parts.sign, list(parts.digits), parts.exponent],
            }
        if type(value) is float:
            return {"kind": "float8", "bits": struct.pack(">d", value).hex()}
        return {"kind": type(value).__name__, "value": value}

    class ObservedCursor(psycopg.Cursor):
        def execute(self, query: Any, params: Any = None, **kwargs: Any):
            nonlocal selected_count
            self.selected_aggregate = False
            if (
                type(query) is str
                and hashlib.sha256(query.encode()).hexdigest() in selected_queries
            ):
                self.selected_aggregate = True
                selected_count += 1
                (cast(Path, current_folder) / "selected-sql.json").write_text(
                    json.dumps(
                        {"sql": query, "params": {k: wire(v) for k, v in params.items()}}, indent=2
                    )
                    + "\n"
                )
            return cast(Any, super().execute)(query, params, **kwargs)

        def fetchall(self):
            rows = super().fetchall()
            if not self.selected_aggregate:
                return rows
            (cast(Path, current_folder) / "raw-sql.pickle").write_bytes(
                pickle.dumps(rows, protocol=5)
            )
            value = {
                "columns": [
                    {"name": c.name, "oid": c.type_code} for c in cast(Any, self.description)
                ],
                "rows": [[wire(v) for v in row] for row in rows],
            }
            (cast(Path, current_folder) / "raw-sql.json").write_text(
                json.dumps(value, indent=2) + "\n"
            )
            return rows

    capture = Path(raw_out)
    capture.mkdir(exist_ok=False)

    def connection():
        conn = psycopg.connect(
            host=str(socket),
            port=port,
            user=user,
            dbname="postgres",
            autocommit=True,
            cursor_factory=ObservedCursor,
        )
        conn.adapters.register_dumper(float, FloatBinaryDumper)
        return conn

    results = []
    diagnostics = []
    for i, case in enumerate(manifest["cases"]):
        folder = capture / str(i).zfill(2)
        folder.mkdir()
        current_folder = folder
        selected_count = 0
        request = checked(root, case["request"])
        expected = checked(root, case["expected"])
        try:
            actual = evaluate_utility_si(
                case["ruleId"],
                connection,
                request["scope"],
                request["equipmentKind"],
                request["bindings"],
                request["relations"],
                request["parameters"],
            )
        except BaseException as error:
            (folder / "exception.pickle").write_bytes(pickle.dumps(error, protocol=5))
            (folder / "traceback.txt").write_text(traceback.format_exc())
            raise
        (folder / "raw-return.pickle").write_bytes(pickle.dumps(actual, protocol=5))
        (folder / "raw-return.json").write_text(json.dumps(actual, indent=2) + "\n")
        expected_sql = checked(root, case["expectedSQL"])
        raw_sql = json.loads((folder / "raw-sql.json").read_bytes())
        sql_errors = differences(raw_sql, expected_sql)
        if selected_count != 1:
            sql_errors.append("/sqlCalls: selected kernel must delegate exactly once")
        errors = sql_errors + differences(actual, expected)
        (folder / "comparison.json").write_text(
            json.dumps({"differences": errors}, indent=2) + "\n"
        )
        if errors:
            raise ValueError("Utility first mismatch: " + "; ".join(errors))
        results.append(
            {
                "ruleId": case["ruleId"],
                "caseId": case["caseId"],
                "level": 1,
                "pass": True,
                "differences": [],
                "implementationVersion": __version__,
                "runtimeVersion": "PostgreSQL17.12/psycopg"
                + psycopg.__version__
                + "/Python"
                + platform.python_version(),
            }
        )
        diagnostics.append({"ruleId": case["ruleId"], "caseId": case["caseId"], "response": actual})
    return {
        "schemaVersion": "oba-profile-report-v1",
        "evaluationProfile": PROFILE,
        "membershipManifest": reference,
        "language": "sql",
        "engine": "PostgreSQL17.12",
        "corpusDigest": profile_digest(root, language),
        "results": results,
    }, diagnostics
