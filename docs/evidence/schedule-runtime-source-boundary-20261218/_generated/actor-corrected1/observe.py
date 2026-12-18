"""ONE first original-PG TEXT insertion/scalar observation. No detector SQL or candidate import."""

import argparse
from decimal import Decimal
import hashlib
from importlib import metadata
import json
from pathlib import Path
import sys
import struct


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe(value):
    if type(value) is float:
        return {"nativeClass": "float64", "repr": repr(value),
                "bigEndianBits": struct.pack(">d", value).hex()}
    if type(value) is dict:
        return {key: safe(item) for key, item in value.items()}
    if type(value) in (tuple, list):
        return [safe(item) for item in value]
    return value


def write(path, value):
    with path.open("xb") as stream:
        stream.write(json.dumps(safe(value), ensure_ascii=True, allow_nan=False, indent=2).encode() + b"\n")


def points(value):
    return [ord(char) for char in value] if type(value) is str else None


def failure(error):
    result = {
        "module": type(error).__module__, "class": type(error).__qualname__,
        "repr": repr(error), "message": str(error), "argsRepr": repr(error.args),
        "sqlstate": getattr(error, "sqlstate", None),
    }
    diag = getattr(error, "diag", None)
    if diag is not None:
        result["primaryMessage"] = diag.message_primary
        result["severity"] = diag.severity
    return result


def observe(args):
    manifest = json.loads(args.manifest.read_bytes())
    for row in manifest["inputs"]:
        if sha(Path(row["path"])) != row["sha256"]:
            raise RuntimeError("Frozen source/recipe/runtime input differs: " + row["path"])
    args.out.mkdir()
    (args.out / "used-source-runtime-manifest.json").write_bytes(args.manifest.read_bytes())
    recipes = json.loads(args.recipes.read_bytes())
    if len(recipes["members"]) != 13 or len({r["id"] for r in recipes["members"]}) != 13:
        raise RuntimeError("Source recipe membership differs")
    base_raw = (args.recipes.parent / "base-original.json").read_bytes()
    if hashlib.sha256(base_raw).hexdigest() != recipes["base"]["sha256"]:
        raise RuntimeError("Original valid base request differs")
    inherited = []
    for record in recipes["members"]:
        raw = (args.recipes.parent / record["file"]).read_bytes()
        expected = (base_raw[:record["sourceByteStart"]] + record["replacementToken"].encode("ascii")
                    + base_raw[record["sourceByteEnd"]:])
        if raw != expected or hashlib.sha256(raw).hexdigest() != record["sha256"]:
            raise RuntimeError("Recipe changed outside its declared string token")
        replacement = json.loads(record["replacementToken"])
        if type(replacement) is not str or not replacement:
            raise RuntimeError("Recipe must preserve original admitted nonempty STRING kind")
        inherited.append({"id": record["id"], "outsideStringTokenExact": True,
                          "paramsPollClocksRolesExactToQualifiedBase": True,
                          "completeProtocolValidity": "Inherited from original accepted base plus admitted string-only edit; not a candidate validator invocation"})
    write(args.out / "protocol-inheritance-before.json", inherited)
    params = json.loads(args.parameters.read_bytes())
    roles = sorted(set(params["actualSqlRoles"]) | set(params["declaredRoles"]))
    # Source driver import is deliberately after input/source freeze checks.
    import psycopg
    from psycopg import sql

    write(args.out / "driver-before.json", {
        "python": sys.version, "executable": sys.executable,
        "psycopg": metadata.version("psycopg"),
        "psycopgBinary": metadata.version("psycopg-binary"),
        "pqImplementation": psycopg.pq.__impl__, "libpqVersion": psycopg.pq.version(),
        "module": psycopg.__file__, "moduleSha256": sha(Path(psycopg.__file__)),
        "detectorImports": sorted(name for name in sys.modules if name.startswith((
            "open_building_analytics", "oba_schedule_sql", "packages.sql.schedule_runtime"
        ))),
    })
    forbidden = sorted(name for name in sys.modules if name.startswith((
        "open_building_analytics", "oba_schedule_sql", "packages.sql.schedule_runtime"
    )))
    if forbidden:
        raise RuntimeError("Unexpected native detector import before original source observation")
    connection = psycopg.connect(args.dsn, autocommit=True)
    outcomes = []
    try:
        cursor = connection.cursor()
        cursor.execute("SET client_encoding = 'UTF8'")
        cursor.execute("SET TIME ZONE 'UTC'")
        cursor.execute("SET extra_float_digits = 3")
        cursor.execute("SELECT version(),current_setting('server_encoding'),d.datctype,d.datcollate,"
                       "current_setting('TimeZone'),pg_backend_pid(),current_setting('server_version_num') "
                       "FROM pg_database d WHERE d.datname=current_database()")
        server = cursor.fetchone()
        write(args.out / "server-before.json", {"values": server,
              "portabilityLimit": "Actual Homebrew17.12 platform observation only; external dynamically loaded PostgreSQL/server-system libraries are not fully hash-pinned; not an OS/hermetic or cross-platform proof"})
        if server[-1] != "170012" or server[1] != "UTF8" or server[4] != "UTC":
            raise RuntimeError("Declared PostgreSQL17.12/UTF8/UTC runtime required before helper/INSERT")
        helper = args.helper.read_bytes()
        (args.out / "used-original-helper.sql").write_bytes(helper)
        cursor.execute(helper.decode("utf-8"))
        cursor.execute("SELECT pg_get_functiondef('fdd.try_double(text)'::regprocedure)")
        write(args.out / "helper-installed.json", {
            "sourceSha256": hashlib.sha256(helper).hexdigest(),
            "actualFunctionDefinition": cursor.fetchone()[0],
        })
        for record in recipes["members"]:
            case = args.out / record["id"]
            case.mkdir()
            raw = (args.recipes.parent / record["file"]).read_bytes()
            if hashlib.sha256(raw).hexdigest() != record["sha256"]:
                raise RuntimeError("Raw source recipe differs")
            (case / "request.json").write_bytes(raw)
            request = json.loads(raw, parse_float=Decimal)
            write(case / "decoded-strings-before.json", {
                "equipment": {k: {"value": v, "points": points(v)}
                              for k, v in request["equipment"].items()},
                "occupancy": [{"value": v, "points": points(v)}
                              for v in request["columns"]["occupancy_status"]],
                "protocolValidityBasis": "Independent lexical recipe changes only an admitted nonempty STRING; all remaining validated base bytes exact",
                "sourceCodeHypothesis": record["sourceCodeHypothesis"],
            })
            # Exact archived observer138..154 schema/mapping. No BLOB, clipping or fallback.
            cursor.execute("DROP TABLE IF EXISTS pg_temp.history")
            definitions = [sql.SQL("equipment_id text"), sql.SQL("timestamp_utc timestamptz")]
            definitions += [sql.SQL("{} {}").format(
                sql.Identifier(role), sql.SQL("text" if role == "occupancy_status" else "double precision")
            ) for role in roles]
            create = sql.SQL("CREATE TEMP TABLE history ({})").format(sql.SQL(",").join(definitions))
            cursor.execute(create)
            rows = []
            for index, timestamp in enumerate(request["timestampsUtc"]):
                row = [request["equipment"]["id"], timestamp]
                for role in roles:
                    value = request["columns"].get(role, [None] * len(request["timestampsUtc"]))[index]
                    row.append(None if value is None else value if isinstance(value, str) else str(value))
                rows.append(row)
            placeholders = [sql.SQL("%s::text"), sql.SQL("%s::timestamptz")]
            placeholders += [sql.SQL("%s::text" if role == "occupancy_status" else "%s::double precision")
                             for role in roles]
            insert = sql.SQL("INSERT INTO history VALUES ({})").format(sql.SQL(",").join(placeholders))
            write(case / "transport-before.json", {
                "createSql": create.as_string(connection), "insertSql": insert.as_string(connection),
                "rows": rows, "types": ["text", "timestamptz"] + [
                    "text" if role == "occupancy_status" else "float8" for role in roles
                ],
                "detectorSELECTs": 0,
            })
            inserted_strings = [request["equipment"]["id"]] + [
                value for value in request["columns"]["occupancy_status"] if type(value) is str
            ]
            text_domain_failure = any(
                "\x00" in value or any(0xD800 <= ord(char) <= 0xDFFF for char in value)
                for value in inserted_strings
            )
            try:
                cursor.executemany(insert, rows)
            except Exception as error:
                # These are observations, NOT guessed expected error strings or a screen envelope.
                observation = {"phase": "originalTextAdaptationOrInsertion", "failure": failure(error),
                               "originalDetectorSELECTs": 0, "scientificResult": None,
                               "scalarSELECTs": 0, "retried": False}
                write(case / "first-observation.json", observation)
                outcomes.append({"id": record["id"], **observation})
                if not text_domain_failure or not isinstance(error, (UnicodeError, ValueError, psycopg.DataError)):
                    raise RuntimeError("Unexpected original INSERT/setup failure; first observation retained") from error
                # Autocommit mapping is the original observer's; synchronize only by rollback.
                connection.rollback()
                continue
            if text_domain_failure:
                write(case / "unexpected-insert-success.json", {
                    "phase": "originalTextInsertion", "insertSucceeded": True,
                    "sourceCodeHypothesisUnexpected": True, "scalarSELECTs": 0,
                    "originalDetectorSELECTs": 0, "scientificResult": None,
                })
                raise RuntimeError("Unrepresentable source TEXT unexpectedly inserted; HOLD")
            # Only storage/scalar observations, never the source detector/renderer SELECTs.
            statement = (
                "SELECT equipment_id,occupancy_status,"
                "encode(convert_to(equipment_id,'UTF8'),'hex'),"
                "encode(convert_to(occupancy_status,'UTF8'),'hex'),"
                "lower(trim(occupancy_status)),fdd.try_double(occupancy_status) "
                "FROM history ORDER BY timestamp_utc"
            )
            write(case / "scalar-command-before.json", {"sql": statement, "detectorSELECTs": 0})
            cursor.execute(statement)
            observed = cursor.fetchall()
            observation = {"phase": "originalTextInsertionAndScalar", "rows": observed,
                           "originalDetectorSELECTs": 0, "scientificResult": None,
                           "scalarSELECTs": 1, "retried": False}
            write(case / "first-observation.json", observation)
            outcomes.append({"id": record["id"], **observation})
        write(args.out / "complete-first.json", {
            "recipes": outcomes, "count": len(outcomes), "originalDetectorSELECTs": 0,
            "candidateCalls": 0, "sourceFddReplays": 0,
        })
    finally:
        connection.close()
    after = []
    for row in manifest["inputs"]:
        actual = sha(Path(row["path"]))
        after.append({"path": row["path"], "sha256": actual})
        if actual != row["sha256"]:
            raise RuntimeError("Post-observation source/runtime/input drift")
    write(args.out / "inputs-after.json", after)


def main():
    parser = argparse.ArgumentParser()
    for name in ("manifest", "recipes", "parameters", "helper", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--dsn", required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError("Refusing an existing source observation directory")
    try:
        observe(args)
    except Exception as error:
        if args.out.is_dir():
            write(args.out / "first-unexpected-failure.json", failure(error))
        raise


if __name__ == "__main__":
    main()
