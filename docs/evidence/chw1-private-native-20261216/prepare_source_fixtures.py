"""Copy immutable original query bodies for private matching; never evaluate a rule."""

import hashlib
import json
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PACKETS = (
    ("chw1-original-postgresql-probe-20261216", "first-original-probes.tar.gz", 57),
    ("chw1-time-scale-postgresql-probe-20261216", "first5-and-resumed5-original-probes.tar.gz", 10),
)


def main():
    destination = HERE / "_generated/source-observations"
    destination.mkdir(parents=True, exist_ok=False)
    records = []
    for packet, name, count in PACKETS:
        base = ROOT / "docs/evidence" / packet / "_generated"
        index = json.loads((base / "oracle-derived-index.json").read_bytes())
        manifest = {r["path"]: r for r in json.loads((base / "manifest.json").read_bytes())}
        assert len(index["records"]) == count
        with tarfile.open(base / name) as tar:
            for case in index["records"]:
                if "originalRawResponse" in case:
                    response = case["originalRawResponse"]["externalPath"]
                else:
                    response = case["files"]["actual-original-source.json"]["path"]
                folder = Path(response).parent
                selected = {}
                for stem in ("frozen-input-and-expectation.json", "actual-original-source.json"):
                    path = (folder / stem).as_posix()
                    data = tar.extractfile(path).read()
                    assert hashlib.sha256(data).hexdigest() == manifest[path]["sha256"]
                    target = destination / case["id"] / stem
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)
                    selected[stem] = {
                        "sha256": hashlib.sha256(data).hexdigest(),
                        "archivePath": path,
                    }
                records.append({"id": case["id"], "sourcePacket": packet, "files": selected})
    assert len(records) == 67 and len({r["id"] for r in records}) == 67
    (HERE / "_generated/source-fixtures-index.json").write_text(
        json.dumps(
            {
                "scope": "Exact original source bytes; no candidate expected generation",
                "records": records,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
