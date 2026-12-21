"""Check draft source bindings against exact records, without executing adapters."""

import hashlib
import json
from pathlib import Path
from typing import Any


def binding_errors(root: Path, row: dict[str, Any]) -> list[str]:
    binding = row.get("sourceBinding")
    if binding is None:
        return []
    name = row["currentName"]
    relative = Path(binding["source"])
    path = root / relative
    if relative.is_absolute() or ".." in relative.parts:
        return [f"{name}: source binding must stay inside the repository"]
    alias = root
    has_alias = False
    for part in relative.parts:
        alias /= part
        has_alias |= alias.is_symlink()
    if not path.resolve().is_relative_to(root.resolve()) or has_alias:
        return [f"{name}: source binding must stay inside the repository"]
    try:
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != binding["sha256"]:
            return [f"{name}: source binding hash differs from pinned contract"]
        record = json.loads(raw)
        for token in binding["pointer"].split("/")[1:]:
            token = token.replace("~1", "/").replace("~0", "~")
            if isinstance(record, list):
                if not token.isdecimal() or token != str(int(token)):
                    raise ValueError("array pointer needs a canonical nonnegative index")
                record = record[int(token)]
            else:
                record = record[token]
        if not isinstance(record, dict):
            raise ValueError("binding must select an object")
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return [f"{name}: source binding record does not resolve"]
    errors = []
    expected = {
        "sourceRole": record.get("sourceRole", record.get("logicalRole")),
        "sourceUnit": record.get("sourceUnit", record.get("sourceUnitWitness")),
        "canonicalToSource": record.get("canonicalToSource"),
    }
    for field, value in expected.items():
        if field in binding and binding[field] != value:
            errors.append(f"{name}: source binding {field} differs from contract")
    if record.get("canonicalRole", record.get("proposedRoleId")) != name:
        errors.append(f"{name}: source binding selects a different canonical role")
    return errors
