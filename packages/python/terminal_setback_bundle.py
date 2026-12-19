"""Closed terminal-setback artifact inclusion; no evaluator imports or source fallback."""

import ast
import hashlib
import json
from pathlib import Path


def _sha(body):
    return hashlib.sha256(body).hexdigest()


def _file(anchor, name):
    relative = Path(name)
    if relative.is_absolute() or not relative.parts or ".." in relative.parts:
        raise RuntimeError("Invalid terminal-setback resource path")
    if anchor.is_symlink() or not anchor.is_dir():
        raise RuntimeError("Aliased terminal-setback resource anchor")
    node = anchor
    for part in relative.parts:
        node = node / part
        if node.is_symlink():
            raise RuntimeError("Aliased terminal-setback resource component")
    if not node.is_file() or not node.resolve().is_relative_to(anchor.resolve()):
        raise RuntimeError("Missing terminal-setback owned member")
    return node


def bundle_terminal_setback(package, includes, target_name):
    package_anchor = package / "src/open_building_analytics"
    if package_anchor.is_symlink() or not package_anchor.is_dir():
        raise RuntimeError("Aliased terminal-setback package anchor")
    module = package / "src/open_building_analytics/terminal_setback"
    contract_path = _file(module, "source/_generated/contract.json")
    contract_body = contract_path.read_bytes()
    declaration = ast.parse(
        _file(module, "_compiled.py").read_bytes().decode("utf-8", errors="strict")
    )
    if (
        len(declaration.body) != 2
        or not isinstance(declaration.body[0], ast.Expr)
        or not isinstance(declaration.body[0].value, ast.Constant)
        or type(declaration.body[0].value.value) is not str
        or not isinstance(declaration.body[1], ast.Assign)
        or len(declaration.body[1].targets) != 1
        or not isinstance(declaration.body[1].targets[0], ast.Name)
        or declaration.body[1].targets[0].id != "CONTRACT_SHA"
        or not isinstance(declaration.body[1].value, ast.Constant)
        or declaration.body[1].value.value != _sha(contract_body)
    ):
        raise RuntimeError("Terminal-setback compiled contract differs")
    contract = json.loads(contract_body)
    if (
        contract["schemaVersion"] != "oba-terminal-setback-physical-v1"
        or contract["profileId"] != "openfdd-vav2-pandas-16b34032-v1"
        or contract["ruleIds"] != ["openfdd.vav-2"]
    ):
        raise RuntimeError("Wrong terminal-setback physical contract")
    names = contract["moduleMembership"]
    if len(names) != len(set(names)):
        raise RuntimeError("Duplicate terminal-setback module member")
    declared = set(names)
    for row in contract["moduleFiles"]:
        if _sha(_file(module, row["path"]).read_bytes()) != row["sha256"]:
            raise RuntimeError("Terminal-setback module byte drift")
    hashed = {row["path"] for row in contract["moduleFiles"]}
    if (
        len(hashed) != len(contract["moduleFiles"])
        or declared - hashed != {"_compiled.py", "source/_generated/contract.json"}
        or not hashed.issubset(declared)
    ):
        raise RuntimeError("Terminal-setback unhashed module membership differs")
    bundle = module / "bundle"
    resources = set()
    for row in contract["resources"]:
        name = row["path"]
        if name in resources or _sha(_file(bundle, name).read_bytes()) != row["sha256"]:
            raise RuntimeError("Terminal-setback resource membership/byte drift")
        resources.add(name)
    actual = set()
    for node in module.rglob("*"):
        if node.is_symlink():
            raise RuntimeError("Aliased terminal-setback module/resource")
        if node.is_dir():
            continue
        if not node.is_file():
            raise RuntimeError("Invalid terminal-setback module/resource kind")
        relative = node.relative_to(module)
        if "__pycache__" not in relative.parts and relative.suffix not in (".pyc", ".pyo"):
            actual.add(relative.as_posix())
    if actual != declared | {"bundle/" + name for name in resources}:
        raise RuntimeError("Terminal-setback closed source membership differs")
    prefix = "src/" if target_name == "sdist" else ""
    for name in sorted(actual):
        includes[str(_file(module, name))] = (
            prefix + "open_building_analytics/terminal_setback/" + name
        )
    card = contract["physicalCard"]
    if card["path"] != "rules/openfdd/vav-2/card.yaml":
        raise RuntimeError("Wrong terminal-setback physical card")
    origin = _file(bundle, card["path"])
    if _sha(origin.read_bytes()) != card["sha256"]:
        raise RuntimeError("Terminal-setback physical card drift")
    destination = "bundled-cards/" if target_name == "sdist" else "open_building_analytics/data/"
    destination += "openfdd/vav-2/card.yaml"
    duplicates = [name for name, target in includes.items() if target == destination]
    if any(Path(name).read_bytes() != origin.read_bytes() for name in duplicates):
        raise RuntimeError("Conflicting terminal-setback physical card")
    if not duplicates:
        includes[str(origin)] = destination
