"""Export an explicitly isolated generated-candidate bundle of frozen literal fixtures."""

import json
from pathlib import Path
from packages.cdl.generator.run import collect

ROOT = Path(__file__).resolve().parents[3]
if __name__ == "__main__":
    path = ROOT / "packages/cdl/build/generated2/bundle.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(collect(ROOT, "*", candidate=True), indent=2) + "\n")
    print(path)
