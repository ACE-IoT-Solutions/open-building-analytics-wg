"""Freeze external five-card status/path-only FCU fixtures, without changing source."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[2]
PATHS = {
    "python": "packages/python/src/open_building_analytics/unitary_fcu/public.py",
    "rust": "packages/rust/crates/oba-rules/src/unitary_fcu/mod.rs",
}


def prepare(out):
    out.mkdir(parents=True, exist_ok=False)
    source = out / "source.tar"
    subprocess.run(["git", "archive", "--output", str(source), "HEAD"], cwd=ROOT, check=True)
    fixture = out / "fixture"
    fixture.mkdir()
    with tarfile.open(source) as archive:
        archive.extractall(fixture, filter="data")
    changes = []
    for slug in (f"fc{i:02d}" for i in range(1, 6)):
        path = fixture / "rules/g36.fcu" / slug / "card.yaml"
        original = json.loads(path.read_bytes())
        card = json.loads(path.read_bytes())
        for language, implementation in PATHS.items():
            capability = card["implementations"][language]
            assert capability["status"] == "not_implemented" and capability["path"] is None
            capability.update(status="implemented", path=implementation)
        restored = json.loads(json.dumps(card))
        for language in PATHS:
            restored["implementations"][language] = original["implementations"][language]
        assert restored == original
        path.write_text(json.dumps(card, indent=2) + "\n")
        changes.append(str(path.relative_to(fixture)))
    # Regenerate only the external Rust metadata bundle to reflect its physical cards.
    subprocess.run(
        ["python3", str(fixture / "scripts/sync_rust_package.py")], cwd=fixture, check=True
    )
    receipt = {
        "sourceCommit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "sourceArchiveSha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "physicalCardsChanged": changes,
        "capabilityFieldsOnly": [f"implementations.{language}.status/path" for language in PATHS],
        "actualSourceCardsChanged": False,
        "fixture": str(fixture),
    }
    (out / "preparation.json").write_text(json.dumps(receipt, indent=2) + "\n")
    for name in ("consumer.py", "consumer.rs"):
        shutil.copyfile(Path(__file__).with_name(name), out / name)
    return fixture


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    prepare(parser.parse_args().out.resolve())
