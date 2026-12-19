"""Read-only source/metadata retrieval. No target imports or constructors."""

from pathlib import Path
import gzip
import hashlib
import json
import subprocess
import urllib.request

ROOT = Path("/tmp/oba-oa1-contract-draft-20261216")
OUT = Path(__file__).resolve().parent
ORIGINAL = Path("/tmp/oba-openfdd-sensor-reference-first-20261217")
PRIMARY = Path("/Users/acedrew/aceiot-projects/open-building-analytics-wg")
PYLIB = Path(
    "/Users/acedrew/.local/share/uv/python/cpython-3.13.14-macos-aarch64-none/lib/python3.13"
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def preserve(data, name, origin, extra=None):
    target = OUT / "source" / (name + ".gz")
    assert not target.exists()
    target.write_bytes(gzip.compress(data, mtime=0))
    return {
        "stored": str(target),
        "storedSha256": digest(target.read_bytes()),
        "rawSha256": digest(data),
        "rawBytes": len(data),
        "origin": origin,
        **(extra or {}),
    }


def main():
    rows = []
    loadedpath = ORIGINAL / "actual-loaded-module-file-pins.json"
    loaded = json.loads(loadedpath.read_bytes())
    for name in ("__init__.py", "decoder.py", "scanner.py", "encoder.py"):
        path = PYLIB / "json" / name
        data = path.read_bytes()
        pin = loaded[str(path)]
        assert len(data) == pin["bytes"] and digest(data) == pin["sha256"]
        rows.append(
            preserve(
                data,
                "stdlib-json-" + name,
                {
                    "path": str(path),
                    "actualLoadedManifest": str(loadedpath),
                    "actualLoadedManifestSha256": digest(loadedpath.read_bytes()),
                },
            )
        )
    prior = ROOT / "docs/plans/rust-sensor-sweeps-native-20261217"
    for name, path in (
        (
            "Modules-_json.c",
            prior / "mixed-fingerprint-source/_generated/source/Modules-_json.c.gz",
        ),
        ("Objects-longobject.c", prior / "repr-precall/_generated/source/Objects/longobject.c.gz"),
        (
            "Objects-floatobject.c",
            prior / "repr-precall/_generated/source/Objects/floatobject.c.gz",
        ),
        ("Objects-dictobject.c", prior / "repr-precall/_generated/source/Objects/dictobject.c.gz"),
        ("Objects-object.c", prior / "parameter-dict-source/_generated/source/Objects-object.c.gz"),
        ("LICENSE", prior / "mixed-fingerprint-source/_generated/source/LICENSE.gz"),
    ):
        rows.append(
            preserve(
                gzip.decompress(path.read_bytes()),
                name,
                {
                    "retained": str(path),
                    "retainedStoredSha256": digest(path.read_bytes()),
                    "tag": "v3.13.14",
                },
            )
        )
    for name in (
        "Python/pystrtod.c",
        "Python/pyhash.c",
        "Python/sysmodule.c",
        "Python/initconfig.c",
        "Include/internal/pycore_long.h",
    ):
        url = "https://raw.githubusercontent.com/python/cpython/v3.13.14/" + name
        data = urllib.request.urlopen(url, timeout=30).read()
        rows.append(
            preserve(
                data,
                name.replace("/", "-"),
                {
                    "url": url,
                    "tag": "v3.13.14",
                    "scope": "authorized immutable source retrieval, no code execution",
                },
            )
        )
    context = []
    for label, path, expected in (
        (
            "original-adapter",
            ORIGINAL / "actors/pandas_reference.py",
            "15f539ce1e015ce2fb5250e9f9fc3bf761a2748d88689244e75d1913eb98a1b5",
        ),
        ("original44-command", ORIGINAL / "pandas-source-plus-dynamic1-first-command.json", None),
        (
            "additional-first-command",
            Path("/tmp/oba-sensor-pandas-additional-reference-first-20261217/command.json"),
            None,
        ),
        (
            "additional39-command",
            Path(
                "/tmp/oba-sensor-pandas-additional-reference-remaining39-first-20261217/command.json"
            ),
            None,
        ),
        (
            "additional18-command",
            Path(
                "/tmp/oba-sensor-pandas-additional-reference-remaining18-first-20261217/command.json"
            ),
            "77e7a2b3bcf53fe5175e33388eb3ceab7fab72f2cf148c07fbf8f38fb3263b34",
        ),
        (
            "later-actual-runtime",
            Path(
                "/tmp/oba-sensor-native-source-runtime-prototype-first-20261218/import-preflight-environment-corrected1/actual-first.json"
            ),
            "2e080b554a03d16a6ed5a061f85ef3d6bd95f829ad45fea5a1934b7720928fa1",
        ),
        (
            "later-runtime-launch",
            Path(
                "/tmp/oba-sensor-native-source-runtime-import-observer-corrected1-20261218/launch-before.json"
            ),
            "ff508437a84c0b90eb081717dbe7340ffa2a6fc4294ba3c7bcf16103815b734c",
        ),
        (
            "primitive19-saved",
            Path(
                "/tmp/oba-sensor-integer-primitives-observer-corrected1-20261218/saved-verification.json"
            ),
            None,
        ),
        (
            "primitive19-before",
            Path("/tmp/oba-sensor-integer-primitives-observer-corrected1-20261218/before.json"),
            None,
        ),
    ):
        data = path.read_bytes()
        if expected:
            assert digest(data) == expected, (label, digest(data), expected)
        context.append(
            preserve(
                data,
                label,
                {"path": str(path), "scope": "saved source/metadata only; no new observations"},
            )
        )
    actor_path = "docs/evidence/openfdd-sensor-pandas-native-plan-20261217/reference_domains.py"
    revisions = subprocess.run(
        ["git", "log", "--all", "--format=%H", "--", actor_path],
        cwd=PRIMARY,
        stdout=subprocess.PIPE,
        check=True,
        text=True,
    ).stdout.splitlines()
    wanted = {"3ef21786": "first", "ef34b943": "remaining39", "88466628": "remaining18"}
    found = {}
    for revision in revisions:
        result = subprocess.run(
            ["git", "show", revision + ":" + actor_path],
            cwd=PRIMARY,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if result.returncode:
            continue
        h = digest(result.stdout)
        for prefix, label in wanted.items():
            if h.startswith(prefix) and label not in found:
                found[label] = preserve(
                    result.stdout,
                    "additional-actor-" + label,
                    {
                        "gitRepository": str(PRIMARY),
                        "gitRevision": revision,
                        "gitPath": actor_path,
                        "shaPrefixFromSavedActorLedger": prefix,
                    },
                )
    assert set(found) == set(wanted.values()), found.keys()
    result = {
        "scope": "SOURCE_ONLY_NO_TARGET_IMPORT_PROBE_CONSTRUCTOR_OR_COMPILER",
        "originalCommit": "16b34032255f76fc4ff527c094c1b63f6f7085bd",
        "cpythonTag": "v3.13.14",
        "sources": rows,
        "contexts": context,
        "additionalActorEpochs": found,
        "policyScope": "Later active4300 is authenticated only in its saved process; historical124 active getter was not captured.",
        "targetCalls": 0,
        "sourceEdits": 0,
    }
    (OUT / "SOURCE.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {
                "sourceFiles": len(rows),
                "savedContexts": len(context),
                "additionalActorEpochs": len(found),
                "sourceManifestSha256": digest((OUT / "SOURCE.json").read_bytes()),
                "targetCalls": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
