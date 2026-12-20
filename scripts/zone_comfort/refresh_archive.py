"""Archive completed metadata-refresh executions without rewriting historical evidence."""

import argparse
import copy
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

BASE = "docs/evidence/zone-comfort-native-20261218/_generated/installed-positive/qualification-index.json"
MODULE = "packages/python/src/open_building_analytics/zone_comfort"
OUTPUT = "docs/evidence/zone-comfort-native-20261218/_generated/metadata-refresh-20261219"
MODULE_EDITS = {
    "_compiled.py",
    "source/_generated/assembly.json",
    "source/_generated/authority-index.json",
    "source/_generated/contract.json",
}
RESOURCE_EDITS = {
    "spec/evaluation-profiles/registry.json",
    "spec/roles/oba-roles.json",
    "spec/rule-card.schema.json",
}


def sha(value):
    return hashlib.sha256(value).hexdigest()


def ref(root, path):
    data = path.read_bytes()
    return dict(path=path.relative_to(root).as_posix(), sha256=sha(data), bytes=len(data))


def encoded(value):
    return (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()


def archive(root, destination, path):
    raw = path.read_bytes()
    compressed = gzip.compress(raw, mtime=0)
    output = destination / "objects" / (sha(raw) + ".gz")
    output.parent.mkdir(parents=True, exist_ok=True)
    if not output.exists():
        output.write_bytes(compressed)
    return dict(**ref(root, output), decodedSHA256=sha(raw), decodedBytes=len(raw))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--work-dir", required=True, type=Path)
    args = parser.parse_args()
    root: Path = args.root
    work: Path = args.work_dir
    destination = root / OUTPUT
    destination.mkdir(parents=True, exist_ok=False)
    old = json.loads((root / BASE).read_bytes())
    identity = copy.deepcopy(old["sourceIdentity"])
    changes = []
    for row in identity["moduleFiles"]:
        new = ref(root, root / row["path"])
        if new["sha256"] != row["sha256"]:
            assert str(Path(row["path"]).relative_to(MODULE)) in MODULE_EDITS
            changes.append(
                dict(path=row["path"], beforeSHA256=row["sha256"], afterSHA256=new["sha256"])
            )
            row.update(new)
    assert len(changes) == 4
    for row in identity["resources"]:
        new = ref(root, root / row["path"])
        assert (root / row["path"]).read_bytes() == (root / row["bundlePath"]).read_bytes()
        if new["sha256"] != row["sha256"]:
            assert row["path"] in RESOURCE_EDITS
            changes.append(
                dict(path=row["path"], beforeSHA256=row["sha256"], afterSHA256=new["sha256"])
            )
            row.update(new)
    assert len(changes) == 7
    identity["contractSHA256"] = sha(
        (root / MODULE / "source/_generated/contract.json").read_bytes()
    )
    assert ref(root, root / identity["globalSDKEntry"]["path"]) == identity["globalSDKEntry"]
    routes = {}
    for route, wheel_folder in [("direct", "direct"), ("sdist", "rebuilt")]:
        wheel = next((work / wheel_folder).glob("*.whl"))
        capture = work / (route + "-capture")
        receipt = json.loads((capture / "receipt.json").read_bytes())
        assert receipt["captureSourceSHA256"] == sha(
            (root / "scripts/zone_comfort/qualify_capture.py").read_bytes()
        )
        assert receipt["comparisonSourceSHA256"] == sha(
            (root / "conformance/zone_comfort_compare.py").read_bytes()
        )
        assert receipt["results"] == old["approvedReportRows"]
        assert len(receipt["outcomes"]) == 27
        assert all(
            r["complete19Fields"] == 19 and r["inputUnchanged"] and not r["warnings"]
            for r in receipt["outcomes"]
        )
        inventory = json.loads((capture / "installed-files.json").read_bytes())
        for row in identity["moduleFiles"]:
            local = "open_building_analytics/zone_comfort/" + str(
                Path(row["path"]).relative_to(MODULE)
            )
            assert inventory[local] == row["sha256"]
        for row in identity["resources"]:
            assert (
                inventory["open_building_analytics/zone_comfort/bundle/" + row["path"]]
                == row["sha256"]
            )
        assert (
            inventory["open_building_analytics/__init__.py"] == identity["globalSDKEntry"]["sha256"]
        )
        wheel_record = dict(
            path=str(wheel), sha256=sha(wheel.read_bytes()), bytes=wheel.stat().st_size
        )
        with zipfile.ZipFile(str(wheel)) as package:
            assert all(
                sha(package.read(name)) == digest
                for name, digest in inventory.items()
                if name.startswith("open_building_analytics/")
            )
        routes[route] = dict(
            wheel=wheel_record,
            captures={
                path.name: archive(root, destination, path)
                for path in sorted(capture.iterdir())
                if path.is_file()
            },
        )
    for case in old["approvedReportRows"]:
        name = case["caseId"] + ".actual.json"
        assert (
            routes["direct"]["captures"][name]["decodedSHA256"]
            == routes["sdist"]["captures"][name]["decodedSHA256"]
        )
    descriptor = dict(
        schemaVersion="oba-zone-metadata-refresh-v1",
        baseIndex=ref(root, root / BASE),
        evaluationSourceCommit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip(),
        sourceIdentity=identity,
        changes=changes,
        unchangedModuleCount=68,
        captureSource=ref(root, root / "scripts/zone_comfort/qualify_capture.py"),
        comparisonSource=ref(root, root / "conformance/zone_comfort_compare.py"),
        sdist=dict(
            path=str(next((work / "sdist").glob("*.tar.gz"))),
            sha256=sha(next((work / "sdist").glob("*.tar.gz")).read_bytes()),
        ),
        routes=routes,
        scope="Fresh installed direct/sdist 27-case metadata refresh; historical additional qualifications and reviews remain historical.",
    )
    path = destination / "refresh.json"
    path.write_bytes(encoded(descriptor))
    print(path.relative_to(root), sha(path.read_bytes()))


if __name__ == "__main__":
    main()
