"""Physical inventory only; never import package or evaluate scientific inputs."""

import hashlib
from pathlib import Path


def tree(root):
    root = Path(root)
    rows, errors = {}, []
    if not root.exists():
        return {"entries": rows, "errors": errors}
    try:
        paths = sorted(root.rglob("*"))
    except OSError as error:
        return {"entries": rows, "errors": [repr(error)]}
    for path in paths:
        try:
            if path.is_symlink():
                errors.append({"path": str(path), "error": "symlink forbidden"})
                continue
            if path.is_file():
                raw = path.read_bytes()
                rows[str(path.relative_to(root))] = {
                    "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "mode": path.stat().st_mode & 0o777,
                }
        except OSError as error:
            errors.append({"path": str(path), "error": repr(error)})
    return {"entries": rows, "errors": errors}


def collect(target):
    return {
        name: tree(Path(target) / name)
        for name in ["context", "dependencies", "tools", "owned-tzif"]
    }
