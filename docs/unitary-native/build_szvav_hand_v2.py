"""Versioned source-99 erratum; literal hand projection, never a detector evaluator."""

import hashlib
import json
import os
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = Path(os.environ.get("OBA_SZVAV_SOURCE_ROOT", BASE.parents[1]))
OLD = BASE / "szvav-hand-cases"
OUT = BASE / "_generated/szvav-hand-v2"
CASES = OUT / "cases"
RENAMES = {
    f"fc{rule}-full-command-below": f"fc{rule}-command-equality" for rule in ("07", "13")
} | {f"fc{rule}-false-AND-missing": f"fc{rule}-true-command-missing" for rule in ("07", "13")}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def teaching(text):
    return (
        text.replace(">=100", ">=99")
        .replace(">= 100", ">= 99")
        .replace("Full-command threshold is100", "Full-command threshold is99")
        .replace("full threshold and FC06", "fixed99 full threshold and FC06")
    )


def project(data, truth, reason):
    # Explicit Root hand assertion: true command99; source fixed99; no expression execution.
    result = data["expected"]["result"]
    trace = data["expected"]["trace"]
    for key in ("raw", "unsuppressedConfirmed", "confirmed"):
        result[key] = [truth, truth]
        trace["segments"][0][key] = truth
    result["summary"].update(
        status="not_assessed" if truth is None else "fault" if truth else "pass",
        reason=reason,
        activeSeconds=60,
        coveredSeconds=0 if truth is None else 60,
        faultSeconds=60 if truth is True else 0,
    )
    trace["rawReason"] = [reason, reason]
    trace["segments"][0].update(
        reason=reason,
        coveredSeconds=0 if truth is None else 60,
        faultSeconds=60 if truth is True else 0,
    )


def emit(name, data, old_name, note):
    path = CASES / name
    authority = data["authority"]
    authority.update(
        status="v2-draft-independent-review-open",
        corpusVersion=2,
        arithmetic="../../teaching/szvav-hand-arithmetic.md",
        sourcePins="../../source-pins.json",
        v1Case=old_name,
        amendmentBasis=note,
        assertedRaw=data["expected"]["result"]["raw"],
        assertedConfirmed=data["expected"]["result"]["confirmed"],
    )
    for key, value in list(authority.items()):
        if isinstance(value, str) and key not in ("v1Case",):
            authority[key] = teaching(value)
    for kind in ("request", "expected", "authority"):
        if note == "unaffected copied hand expectation" and kind in ("request", "expected"):
            path.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(OLD / old_name / f"{kind}.json", path / f"{kind}.json")
        else:
            write(path / f"{kind}.json", data[kind])


def main():
    CASES.mkdir(parents=True, exist_ok=True)
    rows = []
    protected = {p.relative_to(BASE).as_posix(): sha(p) for p in OLD.glob("*/*.json")}
    for name in ("szvav-hand-draft-manifest.json", "szvav-hand-source-pins.json"):
        protected[name] = sha(BASE / name)
    registry_path = SOURCE / "spec/unitary/registry.json"
    registry = json.loads(registry_path.read_text())
    rules = [r for r in registry["rules"] if ".szvav." in r["cardId"]]
    fixed = {
        r["cardId"]: {k: v for k, v in r["operands"].items() if v["stage"] == "fixed"}
        for r in rules
    }
    assert fixed["g36.szvav.fc07"]["fullCommand"]["value"] == 99
    assert fixed["g36.szvav.fc13"]["fullCommand"]["value"] == 99
    for old in sorted(OLD.iterdir()):
        data = {
            kind: json.loads((old / f"{kind}.json").read_text())
            for kind in ("request", "expected", "authority")
        }
        name = RENAMES.get(old.name, old.name)
        note = "unaffected copied hand expectation"
        if old.name in RENAMES:
            missing = "missing" in old.name
            project(data, None if missing else True, "missing_required_input" if missing else None)
            note = "Source fixed fullCommand99; command99>=99 true; original request unchanged."
            data["authority"]["derivation"] = (
                "Published immutable fullCommand fixed99 from pinned typed source. "
                "FC07 S18<SP20-eS1=19 true; FC13 S22>CSP20+eS1=21 true. "
                "Own H99/C99>=99 true, inclusive equality. "
                + (
                    "MissingS instead gives unknown AND true=unknown/missing_required_input; "
                    "raw/unsuppressed/confirmed null; active60covered0fault0."
                    if missing
                    else "True AND true=true; delay0; all truth arrays true; "
                    "summaryfault,activecoveredfault60,reasonnull."
                )
            )
        emit(name, data, old.name, note)
        assert sha(CASES / name / "request.json") == sha(old / "request.json")
        rows.append(
            {
                "v1": old.name,
                "v2": name,
                "requestByteExact": True,
                "expectedByteExact": sha(CASES / name / "expected.json")
                == sha(old / "expected.json"),
                "basis": note,
            }
        )
    for rule, command in [("07", "H"), ("13", "C")]:
        for missing in (False, True):
            old_name = f"fc{rule}-false-AND-missing" if missing else f"fc{rule}-full-command-below"
            data = {
                kind: json.loads((OLD / old_name / f"{kind}.json").read_text())
                for kind in ("request", "expected", "authority")
            }
            data["request"]["columns"][command] = [98, 98]
            # Existing false expectation is the explicitly intended source98 below-threshold assertion.
            data["authority"]["derivation"] = (
                f"Own valid installed {command}98>=fixed99 false; applicable state retained. "
                + (
                    "MissingS makes temperature unknown; unknown AND false=false. "
                    if missing
                    else "FC07 S18<19 or FC13 S22>21 true; true AND false=false. "
                )
                + "All raw/unsuppressed/confirmed false, null rawReason; activecovered60fault0 pass."
            )
            emit(
                f"fc{rule}-command98-" + ("false-AND-missing" if missing else "below-full"),
                data,
                old_name,
                "New source98 case; only own command99 changed to98; explicit false mask.",
            )
    inventory = {
        "registrySha256": sha(registry_path),
        "fixedOperands": fixed,
        "parameterDefaultsAndBounds": {r["cardId"]: r["parameters"] for r in rules},
        "classifierSource": {
            "path": "docs/unitary-native/szvav-transport.md",
            "sha256": sha(SOURCE / "docs/unitary-native/szvav-transport.md"),
            "thresholds": {
                "commandDomain": [0, 100],
                "damperEndpointDomain": [0, 100],
                "inactive": 0,
                "active": ">0",
                "fullOutdoorDamper": 100,
                "minimumEndpoint": "current explicit endpoint",
                "knownStates": [1, 2, 3, 4, 5],
                "multipleMatches": "unknown/ambiguous_state",
                "matches": [
                    "state1: H>0 and C=0 and D=minimumEndpoint",
                    "state2: H=0 and C=0 and minimumEndpoint<D<100",
                    "state3: H=0 and C>0 and D=100",
                    "state4: H=0 and C>0 and D=minimumEndpoint",
                    "state5: complete valid evidence and no match",
                ],
                "invalidContextPriority": [
                    "installed heating",
                    "installed cooling",
                    "damper",
                    "minimum endpoint",
                ],
                "proofDomain": [0, 1],
                "absentCoil": "structurally inactive; never invented measured zero",
            },
        },
        "proseAudit": "Command percent100 remains valid input; predicate fullCommand is99, not classifier/domain100. All selected typed fixed operands/defaults copied directly, no inferred override.",
    }
    write(OUT / "source-constant-inventory.json", inventory)
    shutil.copyfile(BASE / "szvav-hand-source-pins.json", OUT / "source-pins.json")
    for filename in (
        "szvav-hand-arithmetic.md",
        "szvav-hand-protocol.md",
        "szvav-hand-coverage.md",
    ):
        path = OUT / "teaching" / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "V2 source99 erratum; frozen v1 prose retained unchanged.\n\n"
            + teaching((BASE / filename).read_text())
        )
    assert sum(r["expectedByteExact"] for r in rows) == 245
    assert all(sha(BASE / name) == digest for name, digest in protected.items())
    write(
        OUT / "lineage.json",
        {
            "v1FrozenCommit": "242f3e05",
            "v1ProtectedHashes": protected,
            "v1KnownErrata": "Four source99 hand expectation failures; immutable v1 retained; no candidate output used.",
            "originalCases": rows,
            "originalRequestsByteExact": 249,
            "unaffectedExpectedByteExact": 245,
            "addedCommand98Cases": 4,
            "allV1FilesUntouched": True,
        },
    )
    write(
        OUT / "manifest.json",
        {
            "corpusId": "oba-szvav-independent-hand-v2",
            "version": 2,
            "status": "draft-independent-review-open",
            "lineageSha256": sha(OUT / "lineage.json"),
            "sourceInventorySha256": sha(OUT / "source-constant-inventory.json"),
            "cases": [
                {
                    "id": p.name,
                    "files": {
                        kind: sha(p / f"{kind}.json")
                        for kind in ("request", "expected", "authority")
                    },
                }
                for p in sorted(CASES.iterdir())
            ],
            "caseCount": 253,
            "globalAdmission": False,
            "nativeReplay": "not run",
        },
    )


if __name__ == "__main__":
    main()
