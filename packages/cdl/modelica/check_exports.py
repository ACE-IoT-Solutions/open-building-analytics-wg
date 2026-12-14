"""External compiler/roundtrip evidence; never evaluates a fault predicate."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def call(command, cwd, log, env=None):
    result = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, timeout=300)
    log.write_text(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f"Command exited {result.returncode}: {log}")
    return result.stdout


def value(item):
    if item is None:
        return None
    if item["type"] in ["integer", "real"]:
        if item["type"] == "integer" and abs(item["value"]) > 2**53:
            raise RuntimeError("Integer comparison exceeds exact binary64 structural profile")
        return ("number", float(item["value"]).hex())
    return item


def units(item, data_type=None):
    # Modelica has no separate percent quantity: retain its numeric coordinate,
    # and use dimensionless unit 1. The original SI/percent metadata stays pinned.
    def unit(iri):
        if iri is None:
            return None
        local = iri.replace("#", "/").rsplit("/", 1)[-1]
        return "UNITLESS" if local == "PERCENT" else local

    result = {key: unit(val) for key, val in item.items()}
    if data_type == "Boolean" and result["unit"] is None:
        result["unit"] = "UNITLESS"
    return result


def structure(snapshot):
    snapshot = json.loads(json.dumps(snapshot))
    prefix = snapshot.get("rootName", "rule") + "."
    for instance in snapshot["class"]["body"]["instances"]:
        for assignment in instance["assignments"]:
            v = assignment["value"]
            if v["type"] == "expr" and v["value"].startswith(prefix):
                v["value"] = v["value"][len(prefix) :]
    root = snapshot["class"]
    actual = {a["name"]: a["value"] for a in snapshot["assignments"]}
    parameters = {
        p["name"]: (
            p["data_type"],
            p["dimensions"],
            units(p["units"], p["data_type"]),
            value(actual.get(p["name"], p["default"])),
            value(p["min"]),
            value(p["max"]),
        )
        for p in root["parameters"]
    }
    ports = {
        direction: {
            p["name"]: (
                p["data_type"],
                p["dimensions"],
                units(p["units"], p["data_type"]),
            )
            for p in root[direction]
        }
        for direction in ["inputs", "outputs"]
    }
    instances = {
        i["name"]: (
            i["class"],
            {a["name"]: value(a["value"]) for a in i["assignments"]},
        )
        for i in root["body"]["instances"]
    }

    def endpoint(e):
        return (e["instance"] or "", e["connector"])

    connections = sorted(
        tuple(sorted([endpoint(c["a"]), endpoint(c["b"])])) for c in root["body"]["connections"]
    )
    return {
        "parameters": parameters,
        "ports": ports,
        "instances": instances,
        "connections": connections,
    }


def constraint_roundtrip(original, returned):
    expected = {
        k.removeprefix("urn:oba:cdl:profileParameter:")
        for k in original["class"]["meta"]["annotations"]
        if k.startswith("urn:oba:cdl:profileParameter:")
    }
    actual = {
        p["name"]
        for p in returned["class"]["parameters"]
        if p["meta"]["annotations"].get("S231:isFinal") is True
    }
    return {
        "expectedFinal": sorted(expected),
        "retainedFinal": sorted(actual & expected),
        "missingFinal": sorted(expected - actual),
        "complete": expected <= actual,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exporter", type=Path, required=True)
    parser.add_argument("--cli", type=Path, required=True)
    parser.add_argument("--modelica-json", type=Path, required=True)
    parser.add_argument("--omc", type=Path, required=True)
    parser.add_argument("--buildings", type=Path, required=True)
    parser.add_argument("--msl", type=Path, required=True)
    parser.add_argument("--graphs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    env = {
        **os.environ,
        "MODELICAPATH": str(args.buildings) + os.pathsep + str(args.msl),
    }
    records = []
    for source in sorted(args.graphs.glob("*.jsonld")):
        if source.name.endswith(".execution.jsonld"):
            continue
        identifier = source.name.removesuffix("-card-default-profile.jsonld")
        name = "Oba_" + identifier.replace(".", "_")
        output = args.output / identifier.replace(".", "_")
        output.mkdir(exist_ok=True)
        model = output / (name + ".mo")
        record = {
            "ruleId": identifier,
            "source": str(source),
            "sourceSha256": sha(source),
        }
        try:
            call(
                [str(args.exporter), str(source), str(model)],
                output,
                output / "export.log",
            )
            record["modelSha256"] = sha(model)
            script = "\n".join(
                "loadFile(" + json.dumps(str(args.msl / p)) + ");"
                for p in [
                    "Complex.mo",
                    "ModelicaServices/package.mo",
                    "Modelica/package.mo",
                ]
            )
            script += (
                "\nloadFile(" + json.dumps(str(args.buildings / "Buildings/package.mo")) + ");\n"
            )
            script += "loadFile(" + json.dumps(str(model)) + ");\n"
            script += f"checkModel({name});\ngetErrorString();\ntranslateModel({name});\ngetErrorString();\n"
            (output / "check.mos").write_text(script)
            log = call(
                [str(args.omc), str(output / "check.mos")],
                output,
                output / "compiler.log",
            )
            record["translated"] = (
                log.splitlines()[:5] == ["true"] * 5
                and "completed successfully" in log
                and "\ntrue\n" in log.rsplit("completed successfully", 1)[-1]
                and "Error:" not in log
            )
            if not record["translated"]:
                raise RuntimeError("OpenModelica load/check/translate failed")
            call(
                [
                    "node",
                    "app.js",
                    "-f",
                    str(model),
                    "-o",
                    "cxf",
                    "-d",
                    str(output / "roundtrip"),
                    "-p",
                ],
                args.modelica_json,
                output / "modelica-json.log",
                env,
            )
            candidates = list((output / "roundtrip").rglob("*.jsonld"))
            if len(candidates) != 1:
                raise RuntimeError("Expected exactly one roundtrip graph")
            returned = candidates[0]
            call(
                [str(args.cli), "validate", str(returned), "--format", "json"],
                output,
                output / "published-validation.log",
            )
            for graph, label in [(source, "original"), (returned, "roundtrip")]:
                call(
                    [
                        str(args.exporter),
                        "--snapshot",
                        str(graph),
                        str(output / (label + ".json")),
                    ],
                    output,
                    output / (label + "-read.log"),
                )
            original_snapshot = json.loads((output / "original.json").read_text())
            returned_snapshot = json.loads((output / "roundtrip.json").read_text())
            original = structure(original_snapshot)
            roundtrip = structure(returned_snapshot)
            record["structurallyEqual"] = original == roundtrip
            record["roundtripSha256"] = sha(returned)
            if original != roundtrip:
                record["differentSections"] = [
                    key for key in original if original[key] != roundtrip[key]
                ]
                raise RuntimeError("Roundtrip structural difference")
            record["profileConstraintRoundtrip"] = constraint_roundtrip(
                original_snapshot, returned_snapshot
            )
            if not record["profileConstraintRoundtrip"]["complete"]:
                raise RuntimeError("Published roundtrip loses final profile-parameter constraints")
        except (RuntimeError, subprocess.TimeoutExpired) as failure:
            record["failure"] = str(failure)
        records.append(record)
        print(identifier, record.get("failure", "PASS"), flush=True)
    result = {
        "records": records,
        "total": len(records),
        "passed": sum("failure" not in r for r in records),
        "numericExecution": False,
        "scope": "card-default semantic profiles; locked parameters final",
    }
    (args.output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    if result["passed"] != result["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
