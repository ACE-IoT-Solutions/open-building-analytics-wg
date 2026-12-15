"""Record the private candidate's source/dependency boundary before held replay."""

import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PACKET = Path("/tmp/oba-vpacc-native-blind-contract-20261215")
OVERLAYS = [
    ("identity", Path("/tmp/oba-vpacc-native-blind-contract-identity-overlay-20261215")),
    ("admission", Path("/tmp/oba-vpacc-native-blind-contract-admission-overlay-20261215")),
    ("text", Path("/tmp/oba-vpacc-native-blind-contract-text-overlay-20261215")),
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    excluded = {".git", ".venv", "__pycache__", ".ruff_cache", ".pyrefly_cache"}
    files = {}
    for path in sorted(ROOT.rglob("*")):
        relative = path.relative_to(ROOT)
        if path.is_file() and not any(part in excluded for part in relative.parts):
            if relative.as_posix() != "FREEZE.json":
                files[relative.as_posix()] = digest(path)
    manifest = {
        "status": "private-unadmitted-before-held-replay",
        "sourcePacket": {"path": str(PACKET), "manifestSha256": digest(PACKET / "manifest.json")},
        "sourceOverlays": {
            name: {p.name: digest(p) for p in sorted(directory.iterdir()) if p.is_file()}
            for name, directory in OVERLAYS
        },
        "approvedCopies": {
            name: {
                "sourceSha256": digest(PACKET / "approved-primitives/python" / name),
                "candidateSha256": digest(ROOT / "vpacc_candidate/primitives" / name),
            }
            for name in ["clock.py", "errors.py", "finite.py"]
        },
        "runtime": {
            "python": platform.python_version(),
            "dependencies": {
                dist.metadata["Name"]: dist.version for dist in importlib.metadata.distributions()
            },
        },
        "files": files,
        "provenance": "Only approved same-language primitive copies; all admission, rows, chart, "
        "held accounting and transport code independently handwritten from source packet. "
        "No held history, expected output, prior candidate or sibling code accessed.",
    }
    (ROOT / "FREEZE.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
