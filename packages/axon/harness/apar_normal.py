"""Normal APAR report transport; original hand values are read, never generated."""

import fnmatch
import hashlib
import json
from pathlib import Path
import re
import uuid
import zipfile

from packages.axon.harness.apar_api import IDS, complete, csv_input, parse_native, selected_card
from packages.axon.harness.apar_api import verify_card_witness
from packages.axon.harness.apar_conformance import (
    CAPTURE_PINS,
    DATASET,
    DATASET_SHA,
    compare,
    frozen_capture,
    native_objects,
)
from packages.axon.harness.library_guard import verify_library
from packages.axon.harness.run import ARTIFACTS, execute_script
from packages.axon.harness.source_transport import literal


def identities(repository):
    package = repository / "packages/axon"
    image = verify_library(package, repository)
    with zipfile.ZipFile(package / "lib/xeto/aceiot.oba.xetolib") as archive:
        text = archive.read("lib.xeto").decode("utf-8")
    version = re.search(r'\bversion:\s*"([^"\n]+)"', text)
    if version is None:
        raise ValueError("Compiled APAR library has no version metadata")
    runtime = json.loads((package / "container/runtime.json").read_bytes())
    return version[1], "Haxall" + runtime["version"] + "/image:" + image["imageId"]


def run_apar(repository: Path, selected: set[str], pattern: str = "*") -> list[dict]:
    if not selected or not selected <= set(IDS):
        raise ValueError("Normal APAR selection must contain exact known identifiers")
    for identity in sorted(selected):
        if not fnmatch.fnmatchcase(identity, pattern):
            raise ValueError("APAR selection differs from caller selector")
        selected_card(repository, identity)
    implementation, runtime = identities(repository)
    verify_card_witness(repository)
    body = (repository / DATASET).read_bytes()
    if hashlib.sha256(body).hexdigest() != DATASET_SHA:
        raise ValueError("Original APAR351 membership bytes differ")
    dataset = json.loads(body)
    pairs = [(row["ruleId"], row["caseId"]) for row in dataset]
    if len(pairs) != len(set(pairs)) or len(pairs) != 351:
        raise ValueError("Original APAR351 membership is not closed")
    selected_rows = [row for row in dataset if row["ruleId"] in selected]
    if {row["ruleId"] for row in selected_rows} != selected:
        raise ValueError("Selected APAR condition has no original members")
    for identity in sorted(selected):
        folder = repository / "rules/apar" / identity.removeprefix("apar.") / "vectors"
        actual = {path.parent.name for path in folder.glob("*/case.json")}
        expected = {row["caseId"] for row in selected_rows if row["ruleId"] == identity}
        if actual != expected:
            raise ValueError("Missing/extra APAR member: " + identity)
    captures = {name: frozen_capture(repository, name) for name in CAPTURE_PINS}
    output = ARTIFACTS / ("apar-normal-" + uuid.uuid4().hex)
    output.mkdir(parents=True)
    work = []
    for row in selected_rows:
        directory = output / row["ruleId"] / row["caseId"]
        directory.mkdir(parents=True)
        for item in row["files"]:
            raw = (repository / item["path"]).read_bytes()
            if hashlib.sha256(raw).hexdigest() != item["sha256"]:
                raise ValueError("Frozen APAR case/input/expected differs")
            (directory / Path(item["path"]).name).write_bytes(raw)
        case = json.loads((directory / "case.json").read_bytes())
        if (case["id"], case.get("ruleId", row["ruleId"])) != (row["caseId"], row["ruleId"]):
            raise ValueError("APAR original case identity differs")
        request = {
            "ruleId": row["ruleId"],
            "params": case["params"],
            "aparBinding": case["aparBinding"],
            "streaming": False,
            "input": csv_input(directory / "input.csv"),
        }
        work.append((row, directory, request))
    records = []
    for start in range(0, len(work), 20):
        chunk = work[start : start + 20]
        script = "requests: " + literal([item[2] for item in chunk]) + "\n"
        script += "results: requests.map((request) => obaAparEvaluateUtc(request))\n"
        script += 'echo("OBA_BEGIN"); echo(obaAparJson(results)); echo("OBA_END")\n'
        (output / f"batch-{start:03}.axon").write_text(script)
        label = "apar-normal-" + uuid.uuid4().hex
        (output / f"batch-{start:03}.invocation.json").write_text(
            json.dumps({"label": label}) + "\n"
        )
        try:
            stdout = execute_script(
                script,
                label=label,
                library=True,
                repository=repository,
                isolated_inputs=False,
                output_error_parser=parse_native,
            )
        finally:
            for suffix in ("stdout", "stderr"):
                path = ARTIFACTS / "generated" / (label + "-" + suffix + ".log")
                if path.is_file():
                    (output / f"batch-{start:03}.{suffix}.txt").write_bytes(path.read_bytes())
        actuals = native_objects(stdout)
        if len(actuals) != len(chunk):
            raise ValueError("Incomplete normal APAR native batch")
        for (row, directory, _), (actual, raw) in zip(chunk, actuals, strict=True):
            (directory / "actual-native.json").write_text(raw)
            complete(actual)
            expected = json.loads((directory / "expected.json").read_bytes())
            errors = compare({key: actual[key] for key in expected}, expected)
            identity = (row["ruleId"], row["caseId"])
            for name, capture in captures.items():
                errors += [name + error for error in compare(actual, capture[identity])]
            records.append(
                {
                    "ruleId": identity[0],
                    "caseId": identity[1],
                    "level": 2,
                    "pass": not errors,
                    "differences": errors,
                    "implementationVersion": implementation,
                    "runtimeVersion": runtime,
                }
            )
            (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
            if errors:
                raise ValueError("FIRST normal APAR mismatch preserved: " + str(identity))
    verify_library(repository / "packages/axon", repository)
    verify_card_witness(repository)
    return records
