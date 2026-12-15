"""Required historical economizer audit, separate from portable spec/rules validation."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.economizer_metadata import EVIDENCE, PROFILE  # noqa: E402


def audit(root: Path = ROOT) -> list[str]:
    """Fail closed if original adoption authority or any of its 1557 byte pins is missing."""
    authority = root / EVIDENCE / "input-custody.json"
    if not authority.is_file():
        return [f"Required historical custody authority missing: {authority}"]
    custody = json.loads(authority.read_text())
    entries = custody["cases"]
    errors = []
    if len(entries) != 355 or len({e["adoptedVector"] for e in entries}) != 355:
        errors.append("Historical corpus requires355 distinct vectors")
    if sum(len(e["files"]) for e in entries) != 1557:
        errors.append("Historical corpus requires1557 adopted file pins")
    if custody["profileId"] != PROFILE:
        errors.append("Historical profile identity differs")
    portable = {}
    for path in sorted((root / f"spec/profiles/{PROFILE}/corpus-pins").glob("econ-*.json")):
        corpus = json.loads(path.read_text())
        for case in corpus["cases"]:
            vector = f"rules/openfdd/{corpus['cardId'].split('.')[-1]}/vectors/{case['id']}"
            portable[vector] = case["files"]
    if set(portable) != {e["adoptedVector"] for e in entries}:
        errors.append("Portable corpus identities differ from historical adoption")
    for entry in entries:
        vector = entry["adoptedVector"]
        historical = {Path(pin["path"]).name: pin["sha256"] for pin in entry["files"]}
        if historical != portable.get(vector):
            errors.append(f"Portable pins differ from historical authority: {vector}")
        for pin in entry["files"]:
            target = root / pin["path"]
            if (
                not target.is_file()
                or hashlib.sha256(target.read_bytes()).hexdigest() != pin["sha256"]
            ):
                errors.append(f"Changed historical custody bytes: {pin['path']}")
        expected = root / vector / "expected.json"
        if (
            not expected.is_file()
            or hashlib.sha256(expected.read_bytes()).hexdigest()
            != entry["authority"]["expectedSha256"]
        ):
            errors.append(f"Golden expectation differs from original authority: {vector}")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    errors = audit(args.root)
    print("\n".join(errors) if errors else "355 historical vectors and1557 file pins audited")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
