"""Extra source witnesses only; no target import/evaluation."""

from pathlib import Path
import gzip
import hashlib
import json
import urllib.request

ROOT = Path("/tmp/oba-oa1-contract-draft-20261216")
OUT = Path(__file__).resolve().parent


def main():
    rows = []

    def add(raw, name, origin):
        path = OUT / "source" / (name + ".gz")
        assert not path.exists()
        path.write_bytes(gzip.compress(raw, mtime=0))
        rows.append(
            {
                "stored": str(path),
                "rawBytes": len(raw),
                "rawSha256": hashlib.sha256(raw).hexdigest(),
                "storedSha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "origin": origin,
            }
        )

    url = "https://raw.githubusercontent.com/python/cpython/v3.13.14/Modules/_struct.c"
    add(
        urllib.request.urlopen(url, timeout=30).read(),
        "Modules-_struct.c",
        {"url": url, "tag": "v3.13.14"},
    )
    prior = ROOT / "docs/plans/rust-sensor-sweeps-native-20261217"
    path = prior / "request-projection-source/_generated/source/Objects-abstract.c.gz"
    add(
        gzip.decompress(path.read_bytes()),
        "Objects-abstract.c",
        {"retained": str(path), "storedSha256": hashlib.sha256(path.read_bytes()).hexdigest()},
    )
    for name in ("base", "evidence", "runner"):
        path = prior / f"mixed-fingerprint-source/_generated/original-{name}.py.gz"
        add(
            gzip.decompress(path.read_bytes()),
            "original-" + name + ".py",
            {"retained": str(path), "sourceCommit": "16b34032255f76fc4ff527c094c1b63f6f7085bd"},
        )
    for name in (
        "source_escape.rs",
        "parameter_dict.rs",
        "fingerprint_safe.rs",
        "integer_text.rs",
        "wire/json.rs",
        "wire/serialize.rs",
        "wire/value.rs",
    ):
        path = ROOT / "packages/rust/crates/oba-rules/src/sensor_sweeps_candidate" / name
        add(
            path.read_bytes(),
            "source52-" + name.replace("/", "-"),
            {
                "path": str(path),
                "epoch": "52f159fc15071738b0f0cfca5eeae7f4f2adb11a",
                "scope": "existing code snapshot, no edits",
            },
        )
    path = Path(
        "/Users/acedrew/aceiot-projects/open-building-analytics-wg/docs/evidence/sensor-python-source-runtime-import-successor-20261218/preflight_runtime.py"
    )
    raw = path.read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == "008487265d26c0bd5e66264cc31a73ac2f88bf9f73d1c6c268f38f3c618024f5"
    )
    add(
        raw,
        "later-observer-getter-source.py",
        {
            "path": str(path),
            "launchSourceShaAuthenticated": True,
            "getterSite": "integerLimit=sys.get_int_max_str_digits(), integerInfo=repr(sys.int_info), lines163-164",
        },
    )
    result = {
        "scope": "READ_ONLY_SOURCE_SUPPLEMENT_NO_TARGET_CALLS",
        "sources": rows,
        "sourceEdits": 0,
    }
    (OUT / "SOURCE-SUPPLEMENT.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {
                "additionalSources": len(rows),
                "sha256": hashlib.sha256((OUT / "SOURCE-SUPPLEMENT.json").read_bytes()).hexdigest(),
            }
        )
    )


if __name__ == "__main__":
    main()
