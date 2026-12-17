"""Pin original pandas import/data source without importing or executing it."""

from pathlib import Path
import ast
import hashlib
import json
import posixpath
import subprocess
from collections import Counter

ROOT = Path(__file__).resolve().parents[3]
UP = Path("/tmp/oba-openfdd-source")
OUT = Path(__file__).parent / "_generated"
COMMIT = "16b34032255f76fc4ff527c094c1b63f6f7085bd"
tree = {}
for record in subprocess.check_output(["git", "-C", str(UP), "ls-tree", "-rz", COMMIT]).split(
    b"\0"
):
    if record:
        info, name = record.split(b"\t", 1)
        tree[name.decode()] = tuple(info.decode().split())
pins, cache, failures = {}, {}, []


def sha(body):
    return hashlib.sha256(body).hexdigest()


def blob(path):
    if path in cache:
        return cache[path]
    mode, kind, oid = tree[path]
    assert kind == "blob"
    process = subprocess.run(
        ["git", "-C", str(UP), "show", COMMIT + ":" + path], capture_output=True
    )
    if process.returncode:
        failures.append(
            {"path": path, "objectId": oid, "stderr": process.stderr.decode(errors="replace")}
        )
        raise FileNotFoundError(path)
    raw = process.stdout
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == oid
    output = OUT / "upstream" / path
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(raw)
    pins[path] = {
        "path": str(output.relative_to(OUT)),
        "gitMode": mode,
        "gitBlob": oid,
        "sha256": sha(raw),
        "bytes": len(raw),
    }
    cache[path] = raw
    return raw


def data(path):
    raw = blob(path)
    if tree[path][0] == "120000":
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), raw.decode()))
        assert not target.startswith("../") and target in tree
        pins[path]["resolvedSourcePath"] = target
        return data(target)
    return raw


def resolve(module):
    prefix = module.replace(".", "/")
    return next((p for p in [prefix + ".py", prefix + "/__init__.py"] if p in tree), None)


queue = [
    "open_fdd.rules",
    "open_fdd.rules.cookbook_catalog",
    "open_fdd.rules.runner",
    "open_fdd.rules.base",
    "open_fdd.rules.operational_gate",
    "open_fdd.run_proof",
    "open_fdd.parity.pandas_ref",
    "open_fdd.parity.dataset",
]
visited, imports, external, dynamic = set(), [], set(), []
functions = {}
while queue:
    module = queue.pop(0)
    if module in visited:
        continue
    visited.add(module)
    pieces = module.split(".")
    for size in range(1, len(pieces)):
        parent = ".".join(pieces[:size])
        if resolve(parent) == parent.replace(".", "/") + "/__init__.py":
            queue.append(parent)
    path = resolve(module)
    if path is None:
        continue
    try:
        raw = blob(path)
    except FileNotFoundError:
        continue
    parsed = ast.parse(raw.decode("utf-8-sig"))
    package = module if path.endswith("/__init__.py") else module.rsplit(".", 1)[0]
    functions[path] = {
        n.name: {"start": n.lineno, "end": n.end_lineno}
        for n in parsed.body
        if isinstance(n, (ast.FunctionDef, ast.ClassDef))
    }
    for node in ast.walk(parsed):
        targets = []
        if isinstance(node, ast.Import):
            targets = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            prefix = package.split(".")
            if node.level:
                prefix = prefix[: len(prefix) - node.level + 1]
                base = ".".join(prefix + ([node.module] if node.module else []))
            else:
                base = node.module or ""
            targets = [base] + [base + "." + a.name for a in node.names if a.name != "*"]
        elif isinstance(node, ast.Call) and (
            (isinstance(node.func, ast.Name) and node.func.id == "__import__")
            or (isinstance(node.func, ast.Attribute) and node.func.attr == "import_module")
        ):
            if (
                node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
            ):
                targets = [node.args[0].value]
            else:
                dynamic.append({"path": path, "line": node.lineno, "call": ast.unparse(node)})
        for target in targets:
            if target.startswith("open_fdd") and resolve(target):
                imports.append(
                    {
                        "fromPath": path,
                        "line": node.lineno,
                        "module": target,
                        "scope": "conservative static conditional imports included",
                    }
                )
                queue.append(target)
            elif target and not target.startswith("open_fdd"):
                external.add(target.split(".")[0])
# Conservative static data closure; Git symlink blobs and target bytes both remain evidence.
for path in sorted(tree):
    selected = path in {
        "LICENSE",
        "pyproject.toml",
        "tests/parity/baseline.json",
        "roles/openfdd-roles.json",
        "roles/openfdd-roles.schema.json",
        "sql/fdd/registry.yaml",
        "sql/fdd/runtime_defaults.json",
        "sql/fdd/run_proof.json",
        "sql/fdd/tuning_catalog.json",
        "sql/fdd/oracle_catalog.json",
    }
    selected |= path.startswith("open_fdd/data/") and path.endswith(".json")
    if selected:
        try:
            data(path)
        except FileNotFoundError:
            pass
catalog = ast.parse(blob("open_fdd/rules/cookbook_catalog.py").decode("utf-8-sig"))
registrations = [
    n
    for n in ast.walk(catalog)
    if isinstance(n, ast.Call)
    and isinstance(n.func, ast.Name)
    and n.func.id == "CookbookRule"
    and n.args
    and isinstance(n.args[0], ast.Constant)
]
ids = [n.args[0].value for n in registrations]
assert len(ids) == len(set(ids)) == 83
parity = json.loads(data("open_fdd/data/parity_contract.json"))
source_ids = set(parity["confirm_min"])
alias = {"FC13-SAT-HIGH": "FC13"}
assert len(source_ids) == 89
sql_only = sorted(i for i in source_ids if alias.get(i, i) not in ids)
assert len(sql_only) == 6
cw = []
for n in registrations:
    if n.args[0].value not in {"CW-APR-1", "CW-FAN-1", "CW-OPT-1"}:
        continue
    cw.append(
        {
            "sourceId": n.args[0].value,
            "registration": {
                "path": "open_fdd/rules/cookbook_catalog.py",
                "start": n.lineno,
                "end": n.end_lineno,
            },
            "compute": ast.unparse(n.args[6]),
            "kindExpression": ast.unparse(n.args[3]),
            "requiredRolesExpression": ast.unparse(n.args[4]),
            "parametersExpression": next(
                ast.unparse(k.value) for k in n.keywords if k.arg == "params"
            ),
            "optionalRolesExpression": next(
                (ast.unparse(k.value) for k in n.keywords if k.arg == "optional_roles"), "[]"
            ),
            "confirmSecondsExpression": next(
                ast.unparse(k.value) for k in n.keywords if k.arg == "confirm_seconds"
            ),
        }
    )
assert len(cw) == 3
hand = json.loads((ROOT / "docs/evidence/cw3-source-intake-20261216/hand-index.json").read_bytes())[
    "records"
]
summary = {
    "scope": "SOURCE ONLY; no upstream imports/evaluators/datasets/expected generation",
    "sourceCommit": COMMIT,
    "builtinCookbookRegistrations": 83,
    "sqlIdentities": 89,
    "fc13Alias": alias,
    "sqlOnly6": sql_only,
    "cwRegistrations": cw,
    "existingCwSqlHand68Counts": dict(Counter(r["ruleId"] for r in hand)),
    "laterSourceEpoch": {"APRfan": 4, "APRvalidUnicode": 1},
    "newPandasExecutionCases": 0,
    "historicalBaseline": json.loads(data("tests/parity/baseline.json")),
    "pinnedSourceFiles": len(pins),
    "staticModules": len(functions),
    "missingGitBlobs": failures,
    "externalImportsNotRuntimeQualified": sorted(external),
    "dynamicImportsNotResolvedByExecution": dynamic,
    "closureLimit": "conservative static imports/shippedJSON, not external package/custom hook/environment qualification",
}
for name, value in [
    ("source-pins.json", pins),
    ("static-imports.json", imports),
    ("function-locators.json", functions),
    ("summary.json", summary),
]:
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
print(
    json.dumps(
        {
            k: v
            for k, v in summary.items()
            if k
            not in ["historicalBaseline", "cwRegistrations", "externalImportsNotRuntimeQualified"]
        },
        indent=2,
    )
)
