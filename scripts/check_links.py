"""Check Markdown links, resolving pinned preimages from their original source paths."""

import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
ORIGINS = Path("docs/evidence/preimage-link-origins.json")


def preimage_origins(root: Path) -> dict[Path, Path]:
    registry = json.loads((root / ORIGINS).read_text())
    if registry.get("formatVersion") != 1 or not isinstance(registry.get("files"), list):
        raise ValueError("Invalid preimage link-origin registry")
    origins = {}
    for entry in registry["files"]:
        path, origin = (Path(entry[key]) for key in ("path", "origin"))
        for relative in (path, origin):
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("Preimage link paths must remain inside the repository")
        if not path.as_posix().startswith("docs/evidence/") or path.suffix != ".md":
            raise ValueError("Only explicit archived Markdown preimages may have link origins")
        source, archived = root / origin, root / path
        if not source.is_file() or source.suffix != ".md":
            raise ValueError(f"Missing canonical link origin: {origin}")
        if archived in origins:
            raise ValueError(f"Duplicate preimage link origin: {path}")
        if hashlib.sha256(archived.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"Changed pinned Markdown preimage: {path}")
        origins[archived] = source
    return origins


def check_links(root: Path) -> list[str]:
    origins = preimage_origins(root)
    failures = []
    for folder in ("docs", "spec", "rules"):
        for path in (root / folder).rglob("*.md"):
            if "legacy" in path.relative_to(root).parts:
                continue
            # Preserve archived bytes, but check every link from its recorded original location.
            parent = origins.get(path, path).parent
            for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", path.read_text()):
                target = target.split("#", 1)[0].strip("<>")
                if not target or re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                    continue
                if not (parent / unquote(target)).exists():
                    failures.append(f"{path.relative_to(root)}: missing {target}")
    return failures


def main() -> int:
    try:
        failures = check_links(ROOT)
    except (ValueError, OSError, KeyError, TypeError) as error:
        failures = [str(error)]
    print("\n".join(failures) if failures else "Relative Markdown links resolve.")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
