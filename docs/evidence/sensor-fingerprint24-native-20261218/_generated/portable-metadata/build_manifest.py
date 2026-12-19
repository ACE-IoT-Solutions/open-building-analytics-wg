"""Saved-only closed manifest preparation. No archive extraction or evaluation."""

from pathlib import Path
import hashlib
import json
import os
import stat
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/oba-oa1-contract-draft-20261216")
NATIVE = Path("/tmp/oba-sensor-fingerprint24-native-tests-precall-20261218")
COMPILE = Path("/tmp/oba-sensor-fingerprint24-verification-precall-20261218")
BASES = {
    "native98": {
        "root": Path("/tmp/oba-sensor98-portable-20261218"),
        "manifestSha256": "87d6bca493e1186ab249bcc82763ed9a57aded89d6b98965a1ce13af630cd97c",
        "archiveSha256": "22cab93505732605ceb5b1d79c2ed87233b636e6d86bf241e20632db166d964d",
    },
    "spike-composite26": {
        "root": Path("/tmp/oba-sensor-spike-composite26-portable-20261218"),
        "manifestSha256": "e6b5f47f1df0c0a2f1fef9c28e891e8a332d7420acba687db74c731fe461722e",
        "archiveSha256": "8f1ff27ef5c86c8f8c4b0d60cf47585335a6a48a14e0e662d3e92a9fc8c1ef6c",
    },
}


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for data in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(data)
    return h.hexdigest()


def main():
    bases = {}
    external = {}
    for name, info in BASES.items():
        raw = (info["root"] / "MANIFEST.json").read_bytes()
        assert hashlib.sha256(raw).hexdigest() == info["manifestSha256"]
        assert sha(info["root"] / "proof.tar.gz") == info["archiveSha256"]
        base = json.loads(raw)
        bases[name] = base
        rows = base.get("logicalFiles", base.get("files"))
        for member, row in sorted(rows.items()):
            external.setdefault((row["sha256"], row["bytes"], row["mode"]), (name, member))
    logical = {}
    objects = {}

    def add(path, name, pin=None):
        path = Path(path)
        assert path.is_file(), str(path)
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        mode = stat.S_IMODE(path.stat().st_mode)
        if pin:
            assert (digest, len(raw), mode) == (pin["sha256"], pin["bytes"], pin["mode"]), str(path)
        row = {
            "sourcePath": str(path),
            "sha256": digest,
            "bytes": len(raw),
            "mode": mode,
            "sourceSymlink": {"target": os.readlink(path), "resolved": str(path.resolve())}
            if path.is_symlink()
            else None,
        }
        reference = external.get((digest, len(raw), mode))
        if reference:
            row["storage"] = {"external": reference[0], "member": reference[1]}
        else:
            object_name = "objects/" + digest
            row["storage"] = {"object": object_name}
            objects.setdefault(
                object_name,
                {"sha256": digest, "bytes": len(raw), "mode": 0o444, "sourcePath": str(path)},
            )
        if name in logical:
            assert logical[name] == row, name
        else:
            logical[name] = row

    def tree(path, prefix):
        for file in sorted(Path(path).rglob("*")):
            if file.is_file():
                add(file, prefix + "/" + file.relative_to(path).as_posix())

    source = json.loads((NATIVE / "source-inputs.json").read_bytes())
    for row in source["files"]:
        add(ROOT / row["path"], "source52/" + row["path"], row)
    # Full historical Source92 authority stays in the accepted archive, never the
    # changed current filesystem. No full Git context or old-target reconstruction.
    old_snapshot = json.loads(
        Path(
            "/tmp/oba-sensor-remaining98-testcompile-corrected1-precall-20261218/test-no-run/source-inputs.json"
        ).read_bytes()
    )
    old_rows = bases["native98"]["logicalFiles"]
    epoch92 = []
    for row in old_snapshot["files"]:
        member = "source92/" + row["path"]
        prior = old_rows[member]
        assert all(prior[k] == row[k] for k in ("sha256", "bytes", "mode"))
        epoch92.append(
            {
                "path": row["path"],
                "externalArchive": "native98",
                "member": member,
                "sha256": row["sha256"],
                "bytes": row["bytes"],
                "mode": row["mode"],
            }
        )
    # ee1 was a reviewed source-only owner epoch. The actor changes only a test
    # child link and a new cfg(test) file; the exact ee1 beforeimage is Git-pinned.
    path = "packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/parameters.rs"
    before = subprocess.run(
        ["git", "show", "ee1e5035753a641cf6cbf4ee878dd9cf5e2bfec9:" + path],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
    ).stdout
    block = b'#[cfg(test)]\n#[path = "fingerprint_controls.rs"]\nmod fingerprint_controls;\n\n'
    assert (ROOT / path).read_bytes().replace(block, b"", 1) == before
    beforepath = OUT / "source-ee1-parameters.rs"
    beforepath.write_bytes(before)
    add(beforepath, "source-ee1/parameters.rs")
    deps = json.loads((NATIVE / "dependency-inputs.json").read_bytes())
    for package in deps["packages"]:
        for row in package["members"]:
            add(
                Path(package["root"]) / row["path"],
                "dependencies/" + package["name"] + "-" + package["version"] + "/" + row["path"],
                row,
            )
    runtime = json.loads((NATIVE / "runtime-inputs.json").read_bytes())
    for row in runtime["files"]:
        add(row["path"], "runtime/files/" + row["path"].lstrip("/"), row)
    for directory, data in runtime["directories"].items():
        for row in data["files"]:
            add(
                Path(directory) / row["path"],
                "runtime/directories/" + directory.lstrip("/") + "/" + row["path"],
                row,
            )
    for path, row in runtime["optionalConfiguration"].items():
        if row is not None:
            add(path, "runtime/config/" + path.lstrip("/"), row)
    for row in json.loads((NATIVE / "independent-inputs.json").read_bytes())["files"]:
        add(row["path"], "independent/" + row["path"].lstrip("/"), row)
    for row in json.loads((NATIVE / "historical-artifacts.json").read_bytes())["files"]:
        # The prior archive is an external authority, not another compressed object.
        if row["path"].endswith("/proof.tar.gz"):
            assert row["sha256"] == BASES["native98"]["archiveSha256"]
            continue
        add(row["path"], "historical/" + row["path"].lstrip("/"), row)
    binary = json.loads((NATIVE / "binary-capture.json").read_bytes())
    add(binary["emitted"]["path"], "current-emitted-binary/fingerprint24", binary["emitted"])
    for prefix, path in (
        ("compiler", COMPILE),
        ("native24", NATIVE),
        ("author-compiler", "/tmp/oba-sensor-fingerprint24-author-compile-review-20261218"),
        ("author-saved", "/tmp/oba-sensor-fingerprint24-author-saved-review-20261218"),
        ("parent-source", "/tmp/oba-rust-json-safe-source-parent-review-20261218"),
        ("parent-compiler", "/tmp/oba-sensor-fingerprint24-parent-prereview-20261218"),
        ("parent-native", "/tmp/oba-sensor-fingerprint24-native-parent-prereview-20261218"),
        ("independent-source-peer", "/tmp/oba-sensor-fingerprint24-native-source-peer-20261218"),
        ("parent-saved", "/tmp/oba-sensor-fingerprint24-parent-saved-review-20261218"),
    ):
        tree(path, prefix)
    for name, path in (
        (
            "native98-parent-portable",
            "/tmp/oba-sensor98-parent-portable-review-20261218/receipt.json",
        ),
        (
            "spike-parent-portable",
            "/tmp/oba-spike-composite26-parent-archive-review-20261218/receipt.json",
        ),
    ):
        add(path, "external-parent-reviews/" + name + ".json")
    lineage = {
        "scope": "focused private24 key-preprocessing owner only,23complete fingerprints+1original confirmation escape; not full124/FDD/public/domain qualification",
        "source52": "52f159fc15071738b0f0cfca5eeae7f4f2adb11a",
        "productionSource": "ee1e5035753a641cf6cbf4ee878dd9cf5e2bfec9",
        "controlsBeforeCorrectedSource": "f8a30e574; original18/wrong draft424 retained unexecuted; source-authenticated json_safe correction not observed-output fitting",
        "scientificSource92": epoch92,
        "retainedSPIKE": "23old+3new EXTERNAL accepted composite; not replayed/restamped",
        "overwrittenTarget": "oldbfac/01604fdd/aa44116e bytes are preserved exclusive execution copies/accepted external authorities, NEVER current old-target bytes",
        "currentBinary": binary,
        "compilerArtifactLimits": "Cargo JSON+observed artifact identities retained; disposable earlier check rmeta intermediates may have been overwritten, not recaptured or claimed unchanged",
        "protectedCW": "all3 inventories/guards retained; unrelated unique files remain in owned WT, not copied",
        "limits": [
            "Huge-integer Source decimal-policy and nonstandardJSON/NaN identity unresolved; no caps/global settings.",
            "No arbitrary foreign object/Series/provider/parser/nullable/scientific/public qualification.",
        ],
        "newNativeInvocations": 1,
        "oldScientificReplay": False,
    }
    (OUT / "LINEAGE.json").write_text(json.dumps(lineage, indent=2) + "\n")
    add(OUT / "LINEAGE.json", "LINEAGE.json")
    for name in ("build_manifest.py", "stream.py", "verify.py", "README-DRAFT.md"):
        add(OUT / name, name)
    for path in sorted(OUT.glob("*.first-import-layout.gz")):
        add(path, "metadata-preparation/" + path.name)
    add(OUT / "preparation-note.json", "metadata-preparation/note.json")
    archive_refs = {
        name: {
            "path": str(info["root"] / "proof.tar.gz"),
            "archiveSha256": info["archiveSha256"],
            "manifestPath": str(info["root"] / "MANIFEST.json"),
            "manifestSha256": info["manifestSha256"],
        }
        for name, info in BASES.items()
    }
    manifest = {
        "format": "deduplicated-saved-proof-v1",
        "physicalFiles": objects,
        "logicalFiles": logical,
        "externalArchives": archive_refs,
        "scope": lineage["scope"],
    }
    raw = (json.dumps(manifest, indent=2) + "\n").encode()
    (OUT / "MANIFEST.json").write_bytes(raw)
    summary = {
        "status": "CLOSED_BEFORE_ARCHIVE_STREAM",
        "manifestSha256": hashlib.sha256(raw).hexdigest(),
        "logicalFiles": len(logical),
        "physicalObjects": len(objects),
        "physicalBytes": sum(r["bytes"] for r in objects.values()),
        "externalReferences": sum("external" in r["storage"] for r in logical.values()),
        "externalArchives": archive_refs,
        "nativeInvocations": 1,
        "cases": 24,
        "rawRecords": 260,
        "scientificReplays": 0,
    }
    (OUT / "base-closure.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
