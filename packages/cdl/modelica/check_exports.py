"""External compiler/roundtrip evidence; never evaluates a fault predicate."""

import argparse
import hashlib
import json
import os
import shutil
import sys
from typing import Any
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.cdl.modelica.final_constraints import recover, PROFILE  # noqa: E402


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
    expected |= {
        p["name"]
        for p in original["class"]["parameters"]
        if p.get("meta", {}).get("annotations", {}).get("S231:isFinal") is True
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
        "unexpectedFinal": sorted(actual - expected),
        "complete": expected == actual,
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
    parser.add_argument(
        "--recover-final-from-ast",
        action="store_true",
        help="Explicit OBA raw-AST compatibility layer; preserve bare output",
    )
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
        record: dict[str, Any] = {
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
            if (output / "roundtrip").exists():
                shutil.rmtree(output / "roundtrip")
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
            record["bareProfileConstraintRoundtrip"] = constraint_roundtrip(
                original_snapshot, returned_snapshot
            )
            record["profileConstraintRoundtrip"] = record["bareProfileConstraintRoundtrip"]
            if args.recover_final_from_ast:
                raw_directory = output / "raw-parser"
                if raw_directory.exists():
                    shutil.rmtree(raw_directory)
                call(
                    [
                        "node",
                        "app.js",
                        "-f",
                        str(model),
                        "-o",
                        "raw-json",
                        "-d",
                        str(raw_directory),
                        "-p",
                    ],
                    args.modelica_json,
                    output / "raw-parser.log",
                    env,
                )
                paths = list(raw_directory.rglob("*.json"))
                if len(paths) != 1:
                    raise RuntimeError("Expected exactly one actual raw Modelica AST")
                raw = json.loads(paths[0].read_text())
                if Path(raw.get("modelicaFile", "")).resolve() != model.resolve():
                    raise RuntimeError("Raw AST source path differs from parsed model")
                if (
                    raw.get("checksum")
                    != hashlib.md5(model.read_bytes(), usedforsecurity=False).hexdigest()
                ):
                    raise RuntimeError("Raw AST/source checksum mismatch")
                if sha(model) != record["modelSha256"]:
                    raise RuntimeError("Modelica source changed during external checks")
                compatible = output / "compatibility.jsonld"
                compatible.write_text(
                    json.dumps(recover(raw, json.loads(returned.read_text())), indent=2) + "\n"
                )
                call(
                    [str(args.cli), "validate", str(compatible), "--format", "json"],
                    output,
                    output / "compatibility-validation.log",
                )
                call(
                    [
                        str(args.exporter),
                        "--snapshot",
                        str(compatible),
                        str(output / "compatible.json"),
                    ],
                    output,
                    output / "compatibility-read.log",
                )
                recovered_snapshot = json.loads((output / "compatible.json").read_text())
                if structure(original_snapshot) != structure(recovered_snapshot):
                    raise RuntimeError("Compatibility layer changed structure/value/unit/bounds")
                record["profileConstraintRoundtrip"] = constraint_roundtrip(
                    original_snapshot, recovered_snapshot
                )
                record["compatibility"] = {
                    "profile": PROFILE,
                    "rawAstSha256": sha(paths[0]),
                    "outputSha256": sha(compatible),
                    "authority": "actual parsed Modelica AST only",
                    "reexportFinalFlagsRetained": False,
                }
                # A further export must retain recovered standard constraints too.
                reexport = output / "reexport" / (name + ".mo")
                reexport.parent.mkdir(exist_ok=True)
                call(
                    [str(args.exporter), "--reexport", str(compatible), str(reexport)],
                    output,
                    output / "reexport.log",
                )
                reparse = output / "reexport-raw"
                if reparse.exists():
                    shutil.rmtree(reparse)
                call(
                    [
                        "node",
                        "app.js",
                        "-f",
                        str(reexport),
                        "-o",
                        "raw-json",
                        "-d",
                        str(reparse),
                        "-p",
                    ],
                    args.modelica_json,
                    output / "reexport-raw.log",
                    env,
                )
                parsed = list(reparse.rglob("*.json"))
                if len(parsed) != 1:
                    raise RuntimeError("Expected exactly one re-export raw AST")
                from packages.cdl.modelica.final_constraints import parameter_flags

                if parameter_flags(json.loads(parsed[0].read_text())) != parameter_flags(raw):
                    raise RuntimeError("Re-export changed recovered final constraints")
                record["compatibility"]["reexportFinalFlagsRetained"] = True
                reexport_script = output / "reexport-check.mos"
                reexport_script.write_text(
                    script.replace(json.dumps(str(model)), json.dumps(str(reexport)))
                )
                checked = call(
                    [str(args.omc), str(reexport_script)],
                    reexport.parent,
                    output / "reexport-compiler.log",
                )
                if not (
                    checked.splitlines()[:5] == ["true"] * 5
                    and "completed successfully" in checked
                    and "\ntrue\n" in checked.rsplit("completed successfully", 1)[-1]
                    and "Error:" not in checked
                ):
                    raise RuntimeError("Re-exported Modelica failed load/check/translate")
                record["compatibility"]["reexportTranslated"] = True
            if not record["profileConstraintRoundtrip"]["complete"]:
                raise RuntimeError("Published roundtrip loses final profile-parameter constraints")
        except (RuntimeError, ValueError, subprocess.TimeoutExpired) as failure:
            record["failure"] = str(failure)
        records.append(record)
        print(identifier, record.get("failure", "PASS"), flush=True)
    result = {
        "records": records,
        "total": len(records),
        "passed": sum("failure" not in r for r in records),
        "numericExecution": False,
        "scope": "card-default semantic profiles; exact final constraints; no numerical Modelica execution",
        "compatibilityLayer": PROFILE if args.recover_final_from_ast else None,
        "bareConstraintPassed": sum(
            r.get("bareProfileConstraintRoundtrip", {}).get("complete", False) for r in records
        ),
    }
    (args.output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    if result["passed"] != result["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
