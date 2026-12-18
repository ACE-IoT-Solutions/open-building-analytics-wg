"""Metadata-only freeze; authenticates data without importing actors or libraries."""

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).parent
ROOT = HERE.parents[2]
TARGET = Path("/tmp/oba-sensor-native-source-runtime-prototype-first-20261218")
OUTPUT = Path("/tmp/oba-sensor-native-source-runtime-campaign-first-20261218")
ARTIFACT = Path("/tmp/oba-sensor-duration-default-artifact-corrected1-20261218")
CONSTRUCTION = Path("/tmp/oba-sensor-native-source-runtime-construction-observer-first-20261218")
SELECTION = (
    HERE.parent / "sensor-python-source-runtime-prototype-20261218/_generated/selection.json"
)


def pin(path):
    assert path.is_file() and not path.is_symlink(), str(path)
    body = path.read_bytes()
    return {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


def load(path):
    return json.loads(path.read_bytes())


def main():
    selection = load(SELECTION)
    pins = {}

    def keep(path):
        path = Path(path)
        pins[str(path)] = pin(path)
        return path

    for row in selection["references"].values():
        actual = pin(Path(row["path"]))
        assert actual == {key: row[key] for key in ("bytes", "sha256")}
        keep(row["path"])
    inputs = Path(selection["references"]["public124"]["path"])
    for row in load(inputs)["cases"]:
        for entry in [
            row["request"],
            row["expected"],
            *(row["csv"].get(key) for key in ["input", "configuration"]),
        ]:
            if entry is not None:
                assert pin(Path(entry["path"])) == {key: entry[key] for key in ("bytes", "sha256")}
                keep(entry["path"])
    controls = HERE / "_generated/static-atomic-controls.json"
    for row in load(controls)["cases"]:
        for key in ["payload", "configuration", "expected"]:
            if key in row:
                entry = row[key]
                assert pin(Path(entry["path"])) == {key: entry[key] for key in ("bytes", "sha256")}
                keep(entry["path"])
    for path in (HERE / "actors").glob("*.py"):
        compile(path.read_bytes(), str(path), "exec")
        keep(path)
    keep(controls)
    keep(SELECTION)
    keep(HERE / "clock-expectation-provenance.json")
    for name, expected in load(HERE / "clock-expectation-provenance.json")["witnesses"].items():
        assert pin(Path(name)) == expected
        keep(name)
    keep(HERE / "check_lineage.py")
    keep(HERE / "actor-origins.json")
    prototype = HERE.parent / "sensor-python-source-runtime-prototype-20261218"
    construction = prototype / "_generated/construction-before.json"
    deps_manifest = prototype / "_generated/runtime-MANIFEST.json"
    runtime = load(construction)
    python = runtime["metadataPreflightCommand"][0]
    keep(python)
    keep(construction)
    keep(deps_manifest)
    for path in [
        ARTIFACT / "build-from-source-first/open_building_analytics-0.1.0-py3-none-any.whl",
        ARTIFACT / "build-from-sdist-first/open_building_analytics-0.1.0-py3-none-any.whl",
        TARGET / "construction-complete.json",
        TARGET / "import-preflight-environment-corrected1/actual-first.json",
        TARGET / "import-preflight-environment-corrected1/complete.json",
        Path(
            "/tmp/oba-sensor-native-source-runtime-import-observer-corrected1-20261218/post-custody-receipt.json"
        ),
    ]:
        keep(path)
    trees = {
        "dependencies": {"root": str(TARGET / "dependencies"), "manifest": str(deps_manifest)},
        "data": {
            "root": str(TARGET / "owned-tzif"),
            "manifest": str(CONSTRUCTION / "data-files-after.json"),
        },
    }
    for name in runtime["installedSites"]:
        trees[name] = {
            "root": str(TARGET / name),
            "manifest": str(CONSTRUCTION / (name + "-files.json")),
        }
    for entry in trees.values():
        keep(entry["manifest"])
    actors = HERE / "actors"
    phases = []

    def phase(name, actor, arguments, requests, count_key, expected_count):
        destination = OUTPUT / name
        phases.append(
            {
                "id": name,
                "argv": [
                    python,
                    "-P",
                    "-S",
                    "-B",
                    str(actors / actor),
                    *map(str, arguments),
                    "--out",
                    str(destination),
                ],
                "output": str(destination),
                "requests": requests,
                "completeCountKey": count_key,
                "expectedCount": expected_count,
            }
        )

    proposal = Path("/tmp/oba-sensor-python-profile-proposal-level2-20261218")
    gates = Path(selection["references"]["metadata20"]["path"])
    for label, site, count in [
        ("unregistered-default", "site-default", 8),
        ("registered-positive", "site-gate-positive", 12),
    ]:
        phase(
            "metadata-" + label,
            "gate_actor.py",
            [
                "--site",
                TARGET / site,
                "--dependencies",
                TARGET / "dependencies",
                "--proposal",
                proposal,
                "--controls",
                gates,
                "--fixture",
                label,
            ],
            count,
            "controls",
            count,
        )
    # These exact20 variants do not read proposal postimages; no implicit live input.
    assert all(row["variant"] != "baseline-NIM" for row in load(gates)["cases"])
    helper = TARGET / "site-default/open_building_analytics/sensor_sweeps/duration.py"
    keep(helper)
    phase(
        "duration",
        "duration_actor.py",
        [
            "--dependencies",
            TARGET / "dependencies",
            "--dependency-manifest",
            deps_manifest,
            "--helper",
            helper,
            "--helper-sha256",
            pin(helper)["sha256"],
            "--controls",
            selection["references"]["source80Duration"]["path"],
        ],
        8,
        "observations",
        160,
    )
    phase(
        "clock",
        "clock_actor.py",
        [
            "--dependencies",
            TARGET / "dependencies",
            "--data",
            TARGET / "owned-tzif",
            "--controls",
            selection["references"]["clock12Known9Discovery"]["path"],
            "--routes",
            selection["references"]["newClockRoutes"]["path"],
            "--classification",
            HERE / "clock-expectation-provenance.json",
        ],
        24,
        "constructorRequests",
        24,
    )
    for label, count in [("static", 128), ("atomic", 4)]:
        phase(
            label,
            "control_actor.py",
            [
                "--site",
                TARGET / "site-wheel-positive",
                "--dependencies",
                TARGET / "dependencies",
                "--controls",
                controls,
                "--comparison",
                actors / "campaign.py",
                "--phase",
                label,
            ],
            count,
            "passed",
            count,
        )
    for carrier, site, count in [
        ("json-text", "site-wheel-positive", 124),
        ("json-bytes", "site-sdist-positive", 124),
        ("csv-text", "site-sdist-positive", 123),
        ("csv-bytes", "site-wheel-positive", 123),
    ]:
        phase(
            carrier,
            "public_actor.py",
            [
                "--site",
                TARGET / site,
                "--dependencies",
                TARGET / "dependencies",
                "--dependency-manifest",
                deps_manifest,
                "--dependency-manifest-sha256",
                pin(deps_manifest)["sha256"],
                "--inputs",
                inputs,
                "--comparison",
                actors / "campaign.py",
                "--comparison-sha256",
                pin(actors / "campaign.py")["sha256"],
                "--hand-comparison-sha256",
                pin(actors / "hand_compare.py")["sha256"],
                "--carrier",
                carrier,
            ],
            count,
            "passed",
            count,
        )
    assert sum(row["requests"] for row in phases) == 678
    keep(HERE / "freeze.py")
    plan = {
        "scope": "SOURCE_ONLY_UNEXECUTED_REQUIRES_ROOT_REVIEW",
        "output": str(OUTPUT),
        "environment": runtime["environmentForLaterFreshProcesses"],
        "launcherSha256": pin(HERE / "run_reviewed.py")["sha256"],
        "pins": pins,
        "physicalTrees": trees,
        "phases": phases,
        "totalPlannedRequests": 678,
        "privateActivationOnly": True,
        "currentRoot97Qualification": False,
        "sourceOracleReplay": False,
        "unchangedExpectedPolicies": True,
    }
    launch = HERE / "_generated/launch-before.json"
    launch.write_text(json.dumps(plan, indent=2) + "\n")
    (HERE / "run-command.json").write_text(
        json.dumps(
            {
                "status": "UNEXECUTED_REQUIRES_ROOT_GO",
                "argv": [
                    python,
                    "-P",
                    "-S",
                    "-B",
                    str(HERE / "run_reviewed.py"),
                    "--go",
                    "ROOT_REVIEWED_SOURCE_RUNTIME_678",
                    "--launch-sha256",
                    pin(launch)["sha256"],
                ],
                "environment": runtime["environmentForLaterFreshProcesses"],
            },
            indent=2,
        )
        + "\n"
    )
    print(
        json.dumps(
            {
                "plannedRequests": 678,
                "inputAndSourcePins": len(pins),
                "phases": len(phases),
                "execution": "HELD",
            }
        )
    )


if __name__ == "__main__":
    main()
