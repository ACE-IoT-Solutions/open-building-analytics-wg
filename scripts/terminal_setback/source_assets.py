"""Publish hash-owned handwritten Python as escaped read-only teaching text."""

import ast
import re
from pathlib import Path
from typing import Any
from scripts.terminal_setback.data import AUTHORITY, OUTPUT, PROFILE, RULE, load, raw, sha

MODULE = "packages/python/src/open_building_analytics/terminal_setback/"
CONTRACT = MODULE + "source/_generated/contract.json"


def source_assets(
    root: Path, public: dict[str, bytes], membership: dict[str, str]
) -> list[dict[str, Any]]:
    anchor = ast.parse(raw(root, MODULE + "_compiled.py"))
    values = [
        ast.literal_eval(node.value)
        for node in anchor.body
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "CONTRACT_SHA"
    ]
    if (
        len(values) != 1
        or type(values[0]) is not str
        or not re.fullmatch("[a-f0-9]{64}", values[0])
    ):
        raise ValueError("Missing literal physical source contract anchor")
    contract = load(root, CONTRACT, values[0])
    if any(
        contract[key] != value
        for key, value in dict(
            schemaVersion="oba-terminal-setback-physical-v1",
            profileId=PROFILE,
            authorityId=AUTHORITY,
            outputContractId=OUTPUT,
            ruleIds=[RULE],
        ).items()
    ):
        raise ValueError("Wrong owned source teaching contract identity")
    if contract["membershipManifest"] != membership or contract["physicalCard"] != {
        "path": "rules/openfdd/vav-2/card.yaml",
        "sha256": sha(raw(root, "rules/openfdd/vav-2/card.yaml")),
    }:
        raise ValueError("Source teaching contract differs from current card/membership")
    rows = contract["moduleFiles"]
    if len({r["path"] for r in rows}) != len(rows):
        raise ValueError("Duplicate owned source module")
    files = []
    for reference in rows:
        body = raw(root, MODULE + reference["path"], reference["sha256"])
        if (
            not reference["path"].endswith(".py")
            and reference["path"] != "licenses/OPENFDD-LICENSE"
        ):
            continue
        if reference["path"] == "_compiled.py":
            raise ValueError("Generated contract pin is not handwritten source teaching")
        text = body.decode("utf-8")
        if reference["path"].endswith(".py"):
            ast.parse(text)  # Syntax only; never import or execute the module.
        destination = f"{RULE}/profiles/{PROFILE}/source/{reference['path']}"
        if destination in public and public[destination] != body:
            raise ValueError("Conflicting owned source download")
        public[destination] = body
        files.append(
            dict(
                name=reference["path"],
                path=MODULE + reference["path"],
                url="./vectors/" + destination,
                sha256=sha(body),
                bytes=len(body),
                preview=text if reference["path"] in {"runner.py", "clock.py"} else None,
            )
        )
    if {r["name"] for r in files if r["preview"] is not None} != {"runner.py", "clock.py"}:
        raise ValueError("Owned kernel and clock source are required for teaching")
    return files
