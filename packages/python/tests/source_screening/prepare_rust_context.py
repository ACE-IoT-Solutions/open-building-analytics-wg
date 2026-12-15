"""Owned physical positive build context, never a production build override."""

from pathlib import Path
import hashlib
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[4]


def main():
    target = Path(sys.argv[1]).resolve()
    assert target.name.startswith("oba-screening-positive-") and not target.exists()
    target.mkdir(parents=True)
    for name in ("Cargo.toml", "Cargo.lock"):
        shutil.copyfile(ROOT / name, target / name)
    for name in ("spec", "packages/rust/crates"):
        shutil.copytree(
            ROOT / name, target / name, ignore=shutil.ignore_patterns("target", "__pycache__")
        )
    delta = []
    for path in sorted((ROOT / "rules").rglob("card.yaml")):
        card = json.loads(path.read_text())
        original = json.loads(path.read_text())
        if "sourceScreening" in card["pipeline"]:
            card["implementations"]["rust"]["status"] = "implemented"
            card["implementations"]["rust"]["path"] = (
                "packages/rust/crates/oba-rules/src/screening_profile.rs"
            )
            old = card["implementations"]["rust"]
            card["implementations"]["rust"] = original["implementations"]["rust"]
            assert card == original
            card["implementations"]["rust"] = old
            delta.append(
                {
                    "id": card["id"],
                    "changedFields": ["implementations.rust.status", "implementations.rust.path"],
                }
            )
        destination = target / path.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(card))
    assert len(delta) == 6
    custody = {
        str(path.relative_to(target)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in target.rglob("*")
        if path.is_file()
    }
    (target / "positive-catalog-authority.json").write_text(
        json.dumps(
            {
                "scope": "Six temporary Rust capability entries only; actual API/guards/source compiled, no fake preflight or numerical wrapper",
                "sourceRoot": str(ROOT),
                "delta": delta,
                "sourceFiles": custody,
            },
            indent=2,
        )
        + "\n"
    )
    print(target)


if __name__ == "__main__":
    main()
