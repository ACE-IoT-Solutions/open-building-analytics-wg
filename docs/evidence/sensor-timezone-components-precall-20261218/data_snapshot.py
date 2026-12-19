"""Read-only timezone resource snapshot; no resolver or detector calls."""

import hashlib
import json
import os
from pathlib import Path
import stat


def capture(roots, out=None):
    """Preserve file bytes and explicit directory/file alias metadata."""
    result = []
    for label, raw_root in roots:
        root = Path(raw_root)
        record = dict(
            label=label, path=str(root), exists=root.exists(), resolved=str(root.resolve())
        )
        if not root.exists():
            result.append(record)
            continue
        record["rootAlias"] = os.readlink(root) if root.is_symlink() else None
        members = {}
        if root.is_file():
            paths = [root]
        else:
            paths = []
            directories = []
            for base, dirs, files in os.walk(root, followlinks=False):
                for name in dirs:
                    path = Path(base) / name
                    if path.is_symlink():
                        directories.append(
                            dict(
                                path=str(path.relative_to(root)),
                                target=os.readlink(path),
                                resolved=str(path.resolve()),
                            )
                        )
                paths.extend(Path(base) / name for name in files)
            record["directoryAliasesNotFollowed"] = directories
        for path in sorted(paths):
            relative = str(path.relative_to(root)) if root.is_dir() else root.name
            body = path.read_bytes()
            members[relative] = dict(
                bytes=len(body),
                sha256=hashlib.sha256(body).hexdigest(),
                mode=stat.S_IMODE(path.stat().st_mode),
                symlink=os.readlink(path) if path.is_symlink() else None,
                resolved=str(path.resolve()),
                tzif=body[:4] == b"TZif",
            )
            if out:
                target = Path(out) / label / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(body)
        record["members"] = members
        result.append(record)
    return result


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2) + "\n")
