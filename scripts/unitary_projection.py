"""Expand immutable hand RLE facts for metadata custody checks, never evaluate rules."""

import copy
import csv
import hashlib
import io
import json
import re
from datetime import datetime, timedelta, timezone


def expand_input(d):
    if "input" in d:
        return copy.deepcopy(d["input"])
    r = d["inputRle"]
    ts = [
        t
        for t in range(r["start"], r["through"] + 1, r["stepSeconds"])
        if t not in r.get("omittedTimes", [])
    ]
    rows = []
    state = r.get("initialState")
    changes = dict(r.get("changes", []))
    dictionary = r.get("stateCommandDictionary", {})
    for n, t in enumerate(ts):
        if "stateCycleEveryRow" in r:
            state = r["stateCycleEveryRow"][n % len(r["stateCycleEveryRow"])]
        if t in changes:
            state = changes[t]
        row = {**dictionary.get(str(state), {}), **r["constants"]}
        for x in r.get("originalRowOverrides", []):
            if x["at"] == t:
                row.update({k: v for k, v in x.items() if k != "at"})
        for x in r.get("operatorSuppressionRanges", []):
            if t >= x["from"] and t < x.get("until", float("inf")):
                row["operatorSuppression"] = x["value"]
        rows.append(row)
    keys = list(dict.fromkeys(k for row in rows for k in row))
    return {"timestamps": ts, "columns": {k: [row.get(k) for row in rows] for k in keys}}


def expand_expected(d, ts):
    if "expected" in d:
        return copy.deepcopy(d["expected"])
    r = d["expectedRle"]
    out = {"summary": copy.deepcopy(r["summary"])}
    for field, prefix in [
        ("raw", "raw"),
        ("unsuppressedConfirmed", "unsuppressedConfirmed"),
        ("confirmed", "confirmed"),
    ]:
        if field == "confirmed" and r.get("confirmedSameAsUnsuppressed"):
            out[field] = out["unsuppressedConfirmed"].copy()
            continue
        p = (
            "publicConfirmed"
            if field == "confirmed" and any(k.startswith("publicConfirmed") for k in r)
            else prefix
        )
        points = {}
        for k, v in r.items():
            match = re.fullmatch(re.escape(p) + r"From(\d+)(?:Until\d+)?", k)
            if match:
                points[int(match[1])] = v
        if p + "At" in r:
            points.update({int(k): v for k, v in r[p + "At"].items()})
        # These are explicit piecewise hand facts, never evaluated predicates/timers.
        initial = next(
            (v for k, v in r.items() if re.fullmatch(re.escape(p) + r"Before\d+", k)), None
        )
        out[field] = []
        for t in ts:
            value = initial
            for when, v in sorted(points.items()):
                if t >= when:
                    value = v
            out[field].append(value)
    out["handDiagnostics"] = {
        k: v
        for k, v in r.items()
        if k not in {"summary"}
        and not k.startswith(("raw", "confirmed", "unsuppressedConfirmed", "publicConfirmed"))
    }
    return out


def selected_candidate(root, entry):
    base = root / "docs/evidence/unitary-metadata"
    source = base / "_generated/candidate-witnesses" / entry["source"]
    if entry["source"].endswith("/derived-missing-design-constant/case.candidate.json"):
        source = (
            base
            / "_generated/peer-corrections/szvav/fc06/vectors/derived-missing-design-constant/case.candidate.json"
        )
    if hashlib.sha256(source.read_bytes()).hexdigest() != entry["sourceSha256"]:
        raise ValueError("Frozen input witness digest changed")
    value = json.loads(source.read_text())
    overrides = json.loads(
        (base / "_generated/peer-corrections/editorial-overrides.json").read_text()
    )["overrides"]
    for override in overrides:
        if override["path"] == entry["source"]:
            value[override["replaceField"]] = override["value"]
    return value


def csv_bytes(value):
    """Preserve synthetic Unix seconds exactly; do not invent a modern epoch."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(["timestamp_utc", *value["columns"]])
    for index, tick in enumerate(value["timestamps"]):
        clock = (
            ""
            if tick is None
            else (datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=tick))
            .isoformat()
            .replace("+00:00", "Z")
        )
        writer.writerow([clock, *[column[index] for column in value["columns"].values()]])
    return buffer.getvalue().encode()


def check_projection(root):
    """Check copied literal values and RLE expansion without recomputing an oracle."""
    base = root / "docs/evidence/unitary-metadata"
    entries = json.loads((base / "projection-index.json").read_text())
    errors, identities = [], set()
    for entry in entries:
        identity = (entry["cardId"], entry["caseId"])
        if identity in identities:
            errors.append(f"Duplicate projection identity {identity}")
        identities.add(identity)
        value = selected_candidate(root, entry)
        family, condition = entry["cardId"].rsplit(".", 1)
        target = root / "rules" / family / condition / "vectors" / entry["caseId"]
        case = json.loads((target / "case.json").read_text())
        actual = json.loads((target / "expected.json").read_text())
        if "expectedBinding" in value:
            inputs = expand_input(value) if "input" in value else {"timestamps": [], "columns": {}}
            expected = {
                "policyId": "oba-g36-fcu-sz-60s-v1",
                "error": {"code": value["expectedBinding"]["reason"]},
            }
        else:
            inputs = expand_input(value)
            expected = {
                "policyId": "oba-g36-fcu-sz-60s-v1",
                **expand_expected(value, inputs["timestamps"]),
            }
        if actual != expected:
            errors.append(f"{identity}: copied/expanded expectation differs")
        if (target / "input.csv").read_bytes() != csv_bytes(inputs):
            errors.append(f"{identity}: copied/expanded input differs")
        if case["unitaryBinding"] != value["binding"] or case["params"] != value.get(
            "parametersPatch", {}
        ):
            errors.append(f"{identity}: binding/parameter transport differs")
        if case["kind"] != entry["projectedKind"]:
            errors.append(f"{identity}: kind projection differs")
    if len(entries) != 470:
        errors.append("Expected exactly 470 reviewed condition controls")
    return errors
