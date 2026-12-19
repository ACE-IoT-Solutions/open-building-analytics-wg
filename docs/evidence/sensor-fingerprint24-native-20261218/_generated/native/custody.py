"""Read-only custody helpers; no scientific imports or candidate execution."""

from pathlib import Path
import hashlib
import os
import stat
import tomllib
import json

ROOT = Path("/tmp/oba-oa1-contract-draft-20261216")
CACHE = Path("/tmp/oba-fc06-cargo-cache")
TARGET = Path("/tmp/oba-sensor-rust-compile-target-20261218")
PROTECTED = [
    "docs/evidence/cw3-primary-native-private-20261217/_generated/rust-asof-first",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/rust-typed-raw-first",
    "docs/plans/cw3-public-profile-proposal-20261217/metadata-proposal",
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_entry(path, relative=None):
    assert path.is_file(), str(path)
    return {
        "path": str(path.relative_to(relative)) if relative else str(path),
        "sha256": sha(path),
        "bytes": path.stat().st_size,
        "mode": stat.S_IMODE(path.stat().st_mode),
    }


def links(root):
    return {
        str(path.relative_to(root)): {
            "target": os.readlink(path),
            "resolved": str(path.resolve()),
        }
        for path in sorted(root.rglob("*"))
        if path.is_symlink()
    }


def source():
    crate = ROOT / "packages/rust/crates/oba-rules"
    files = []
    for path in sorted(crate.rglob("*")):
        if path.is_file():
            assert not path.is_symlink(), str(path)
            files.append(file_entry(path, ROOT))
    absent = []
    for name in (
        "Cargo.toml",
        "Cargo.lock",
        ".cargo/config",
        ".cargo/config.toml",
        "rust-toolchain",
        "rust-toolchain.toml",
    ):
        path = ROOT / name
        if path.is_file():
            files.append(file_entry(path, ROOT))
        else:
            absent.append(name)
    for path in sorted((ROOT / "packages/rust").rglob("Cargo.toml")):
        if not path.is_relative_to(crate):
            files.append(file_entry(path, ROOT))
    assert len({row["path"] for row in files}) == len(files)
    return {"root": str(ROOT), "files": files, "absentOptionalPaths": absent}


def dependencies():
    lock = tomllib.loads((ROOT / "Cargo.lock").read_text())
    packages, missing = [], []
    for package in lock["package"]:
        if not package.get("source", "").startswith("registry+"):
            continue
        roots = list(
            (CACHE / "registry/src").glob("*/" + package["name"] + "-" + package["version"])
        )
        if not roots:
            missing.append(package["name"] + "-" + package["version"])
            continue
        assert len(roots) == 1
        root = roots[0]
        packages.append(
            {
                "name": package["name"],
                "version": package["version"],
                "root": str(root),
                "checksum": package["checksum"],
                "members": [file_entry(p, root) for p in sorted(root.rglob("*")) if p.is_file()],
                "links": links(root),
            }
        )
    return {"packages": packages, "notCachedLockPackages": missing}


def protected():
    rows = {}
    for name in PROTECTED:
        root = ROOT / name
        assert root.is_dir(), name
        rows[name] = {
            "files": [file_entry(p, root) for p in sorted(root.rglob("*")) if p.is_file()],
            "links": links(root),
        }
    return rows


def runtime_inventory(description):
    """Do not call compilers here: replay only the declared metadata read set."""
    files = [file_entry(Path(row["path"])) for row in description["files"]]
    directories = {}
    for name in description["directories"]:
        root = Path(name)
        directories[name] = {
            "files": [file_entry(p, root) for p in sorted(root.rglob("*")) if p.is_file()],
            "links": links(root),
        }
    optional = {}
    for name in description["optionalConfiguration"]:
        path = Path(name)
        optional[name] = file_entry(path) if path.is_file() else None
    return {"files": files, "directories": directories, "optionalConfiguration": optional}


def spike_independent_inputs():
    """Closed26 raw pairs + every original604 resource and source-review pin.

    This reads/hashes data only; no TZif parser/constructor, Rust body or source
    numerical function is imported or invoked.
    """
    fixture = Path("/tmp/oba-sensor-spike-whole26-source-precall-20261218")
    manifest = fixture / "MANIFEST.json"
    assert sha(manifest) == "98bd4e55af1b765f0b55361d9cb47e2ee4a1c1f2b52476a59d93e059d112434b"
    members = json.loads(manifest.read_bytes())["cases"]
    assert len(members) == 26 and len({r["caseId"] for r in members}) == 26
    files = [file_entry(manifest)]
    membership = []
    for row in members:
        assert row["handHours"] == row["caseId"].startswith("original44/")
        membership.append({"caseId": row["caseId"], "handHours": row["handHours"]})
        for field in ("request", "expected"):
            pin = row["files"][field]
            copied, original = Path(pin["path"]), Path(pin["original"])
            for path in (copied, original):
                assert not path.is_symlink()
                assert path.stat().st_size == pin["bytes"] and sha(path) == pin["sha256"]
                files.append(file_entry(path))
            assert copied.read_bytes() == original.read_bytes()
    named = ROOT / "docs/plans/rust-sensor-sweeps-native-20261217/named-timezone-source"
    for path in sorted(named.rglob("*")):
        if path.is_file():
            assert not path.is_symlink()
            files.append(file_entry(path))
    data = json.loads((named / "_generated/data-freeze.json").read_bytes())
    authority = Path(data["authority"])
    assert len(data["members"]) == 604
    actual = {p.relative_to(authority).as_posix() for p in authority.rglob("*") if p.is_file()}
    assert actual == set(data["members"])
    pack = (
        ROOT / "packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/data/owned604-tzif.bin"
    ).read_bytes()
    assert hashlib.sha256(pack).hexdigest() == data["packSha256"]
    for key, pin in data["members"].items():
        path = authority / key
        assert not path.is_symlink()
        entry = file_entry(path)
        assert all(entry[k] == pin[k] for k in ("bytes", "sha256", "mode"))
        assert pack[pin["offset"] : pin["offset"] + pin["bytes"]] == path.read_bytes()
        files.append(entry)
    files.append(file_entry(Path(data["baseline"])))
    assert sha(Path(data["baseline"])) == data["baselineSha256"]
    unique = {row["path"]: row for row in files}
    assert len(unique) == len(files)
    return {
        "scope": "source/data only; full26 and all604",
        "membership": membership,
        "files": [unique[name] for name in sorted(unique)],
    }


def independent_inputs():
    """All old SPIKE/data pins plus exact original98 and new source/control docs."""
    prior = spike_independent_inputs()
    files = list(prior["files"])
    fixture = Path("/tmp/oba-sensor-remaining98-source-precall-20261218")
    manifest = fixture / "MANIFEST.json"
    assert sha(manifest) == "9aac5aaae56d0681885ce5865138f6f5d90de05e30a2d4960df6ebdf43d7c6cd"
    files.append(file_entry(manifest))
    members = json.loads(manifest.read_bytes())["cases"]
    assert len(members) == 98 and len({r["caseId"] for r in members}) == 98
    for row in members:
        assert row["handHours"] == row["caseId"].startswith("original44/")
        for field in ("request", "expected"):
            pin = row["files"][field]
            for path in (Path(pin["path"]), Path(pin["original"])):
                assert not path.is_symlink()
                actual = file_entry(path)
                assert all(actual[k] == pin[k] for k in ("sha256", "bytes", "mode"))
                files.append(actual)
    files.append(file_entry(fixture / "escape-leaves3.json"))
    for name in (
        "remaining98-source",
        "request-projection-source",
        "parameter-dict-source",
        "remaining98-observer",
    ):
        directory = ROOT / "docs/plans/rust-sensor-sweeps-native-20261217" / name
        for path in sorted(directory.rglob("*")):
            if path.is_file():
                assert not path.is_symlink()
                files.append(file_entry(path))
    unique = {row["path"]: row for row in files}
    assert len(unique) == len(files)
    return {
        "scope": "source/data only; all original98 plus retained26/all604 and source-review controls",
        "membership": [{"caseId": r["caseId"], "handHours": r["handHours"]} for r in members],
        "retainedSPIKEMembership": prior["membership"],
        "files": [unique[name] for name in sorted(unique)],
    }


_prior_independent_inputs = independent_inputs


def historical_artifacts():
    """Guard preserved exclusive binaries/archive; never old overwritten target."""
    paths = [
        "/tmp/oba-sensor-spike-whole26-native-tests-headroom1-precall-20261218/artifact/spike26-test-binary",
        "/tmp/oba-sensor-spike-affected3-native-tests-precall-20261218/artifact/spike3-test-binary",
        "/tmp/oba-sensor-remaining98-native-tests-precall-20261218/artifact/sensor98-test-binary",
        "/tmp/oba-sensor98-portable-20261218/proof.tar.gz",
        "/tmp/oba-sensor98-portable-20261218/MANIFEST.json",
    ]
    return {
        "scope": "preserved copies/archive; never a current old-target assertion",
        "files": [file_entry(Path(p)) for p in paths],
    }


def independent_inputs():
    prior = _prior_independent_inputs()
    files = list(prior["files"])
    doc = ROOT / "docs/plans/rust-sensor-sweeps-native-20261217"
    for name in ("mixed-fingerprint-source", "fingerprint24-observer"):
        for path in sorted((doc / name).rglob("*")):
            if path.is_file():
                assert not path.is_symlink()
                files.append(file_entry(path))
    fixture = Path("/tmp/oba-sensor-fingerprint24-source-precall-20261218")
    manifest = fixture / "MANIFEST.json"
    assert sha(manifest) == "2d4306cab138f11dc16bc475c0067b95543115c907e0437f9a8fde5e3525ed37"
    frozen = json.loads(manifest.read_bytes())
    assert len(frozen["cases"]) == 24 and frozen["expectedRawRecords"] == 260
    actual_paths = {p.relative_to(fixture).as_posix() for p in fixture.rglob("*") if p.is_file()}
    expected_paths = {"MANIFEST.json"}
    files.append(file_entry(manifest))
    for row in frozen["cases"]:
        for field in ("request", "expected"):
            pin = row["files"][field]
            path = Path(pin["path"])
            assert path.is_relative_to(fixture) and not path.is_symlink()
            entry = file_entry(path)
            assert all(entry[k] == pin[k] for k in ("sha256", "bytes", "mode"))
            files.append(entry)
            expected_paths.add(path.relative_to(fixture).as_posix())
    assert actual_paths == expected_paths
    parent = Path("/tmp/oba-rust-json-safe-source-parent-review-20261218/receipt.json")
    files.append(file_entry(parent))
    unique = {row["path"]: row for row in files}
    assert len(unique) == len(files)
    return {
        "scope": "source/data only: focused24; original98/SPIKE26/604 retained unchanged, never replayed",
        "membership": [{"caseId": r["caseId"], "phases": r["phases"]} for r in frozen["cases"]],
        "retained98Membership": prior["membership"],
        "retainedSPIKEMembership": prior["retainedSPIKEMembership"],
        "files": [unique[name] for name in sorted(unique)],
    }
