"""Source-only catalog intake. Reads pinned Git blobs; never imports upstream code."""

from pathlib import Path
import ast
import hashlib
import json
import re
import subprocess
import tarfile
from collections import Counter

import yaml

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).parent / "_generated"
UPSTREAM = Path("/tmp/oba-openfdd-source")
COMMIT = "16b34032255f76fc4ff527c094c1b63f6f7085bd"
INTAKE = ROOT / "docs/evidence/openfdd-remaining-source-intake-20261215"
consulted = {}
cache = {}


def sha(body):
    return hashlib.sha256(body).hexdigest()


def local(path):
    body = (ROOT / path).read_bytes()
    consulted[path] = sha(body)
    return body


def upstream(path):
    if path not in cache:
        body = subprocess.check_output(["git", "-C", str(UPSTREAM), "show", COMMIT + ":" + path])
        cache[path] = body
        consulted["git:" + COMMIT + ":" + path] = sha(body)
    return cache[path]


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def module_index(path):
    tree = ast.parse(upstream(path).decode("utf-8-sig"))
    functions = {
        n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    imports = []
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom):
            imports.append(
                {"module": n.module, "names": [a.name for a in n.names], "line": n.lineno}
            )
        elif isinstance(n, ast.Import):
            imports.append({"module": None, "names": [a.name for a in n.names], "line": n.lineno})
    rows = {}
    for name, n in functions.items():
        calls = sorted(
            {
                x.func.id
                for x in ast.walk(n)
                if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)
            }
        )
        rows[name] = {
            "start": n.lineno,
            "end": n.end_lineno,
            "localCalls": [x for x in calls if x in functions],
            "otherNamedCalls": [x for x in calls if x not in functions],
        }
    return {"path": path, "sha256": sha(upstream(path)), "imports": imports, "functions": rows}


lock = json.loads(local("spec/upstream/openfdd.lock.json"))
assert lock["commit"] == COMMIT
for name, record in lock["files"].items():
    assert sha(upstream(name)) == record["sha256"]
registry = yaml.safe_load(upstream("sql/fdd/registry.yaml"))["rules"]
reg = {r["rule_id"]: r for r in registry}
assert len(registry) == len(reg) == 89
tuning = {r["rule_id"]: r for r in json.loads(upstream("sql/fdd/tuning_catalog.json"))["rules"]}
roles = json.loads(upstream("roles/openfdd-roles.json"))
archive_path = (
    "docs/evidence/openfdd-breadth-inventory-20261216/_generated/original-inventory.tar.gz"
)
local(archive_path)
with tarfile.open(ROOT / archive_path) as archive:
    old_rows = json.loads(archive.extractfile("missing56.json").read())
    old_represented = json.loads(archive.extractfile("represented33.json").read())
clusters = json.loads(local(str(INTAKE.relative_to(ROOT) / "clusters.json")))["clusters"]
cluster_by_id = {key: c for c in clusters for key in c["ids"]}
represented = {}
# These reviewed aggregate-only namespaces deliberately have no sourceRuleId pipeline field.
explicit = {"openfdd.oa-1": "OA-1", "openfdd.chw-1": "CHW-1"}
for path in sorted((ROOT / "rules/openfdd").glob("*/card.yaml")):
    relative = str(path.relative_to(ROOT))
    card = json.loads(local(relative))
    assert len(card["pipeline"]) == 1
    kind, pipeline = next(iter(card["pipeline"].items()))
    identity = explicit.get(card["id"], pipeline.get("sourceRuleId", pipeline.get("sourceId")))
    assert identity in reg and identity not in represented
    represented[identity] = {
        "cardId": card["id"],
        "cardPath": relative,
        "cardSha256": sha(path.read_bytes()),
        "pipeline": kind,
        "reviewState": card["status"],
        "globalImplementations": {
            language: {key: value for key, value in record.items() if key != "profiles"}
            for language, record in card["implementations"].items()
        },
        "profileCapabilities": {
            language: record.get("profiles", {})
            for language, record in card["implementations"].items()
        },
    }
assert len(represented) == 35 and set(represented) - set(old_represented) == {"OA-1", "CHW-1"}
missing = sorted(set(reg) - set(represented))
assert len(missing) == 54
old = {r["sourceId"]: r for r in old_rows}
assert set(missing) == set(old) - {"OA-1", "CHW-1"}
common_paths = [
    "sql/fdd/render_rule.py",
    "open_fdd/rules/runner.py",
    "open_fdd/rules/base.py",
    "open_fdd/rules/operational_gate.py",
    "open_fdd/rules/mode_delay.py",
    "open_fdd/run_proof.py",
    "open_fdd/analytics/site_model.py",
    "open_fdd/rules/cookbook_catalog.py",
    "open_fdd/rules/economizer_weather.py",
    "open_fdd/rules/sensor_rate.py",
    "open_fdd/rules/sensor_sweep_catalog.py",
    "open_fdd/rules/cross_sensor.py",
    "open_fdd/analytics/occupancy.py",
    "open_fdd/analytics/zone_band.py",
    "open_fdd/analytics/sql_zone_band.py",
    "open_fdd/analytics/weather_resolver.py",
    "open_fdd/quality.py",
    "open_fdd/role_vocab.py",
    "open_fdd/units/convert.py",
    "open_fdd/binding/model.py",
]
modules = {p: module_index(p) for p in common_paths}
for p in ["sql/fdd/runtime_defaults.json", "sql/fdd/run_proof.json", "sql/fdd/oracle_catalog.json"]:
    upstream(p)
rows = []
for identity in missing:
    row = dict(old[identity])
    contract_path = row["sourceContractPath"]
    contract = json.loads(local(contract_path))
    assert contract["registry"] == reg[identity]
    sql = upstream(row["sqlSource"]["path"])
    assert sha(sql) == row["sqlSource"]["sha256"]
    if row["pandasSource"]:
        for f in row["pandasSource"]["functions"]:
            if f["path"] not in modules:
                modules[f["path"]] = module_index(f["path"])
            node = modules[f["path"]]["functions"][f["name"]]
            assert node["start"] == f["start"] and node["end"] == f["end"]
    text = sql.decode("utf-8-sig")
    executable = re.sub(r"--[^\n]*", "", text)
    controls = tuning[identity]["parameters"]
    row["tuningCatalog"] = {
        "path": "sql/fdd/tuning_catalog.json",
        "ruleId": identity,
        "originalLocator": contract["tuningCatalogLocator"],
        "controls": controls,
        "legacyParameters": tuning[identity].get("legacy_parameters"),
    }
    row["sqlInspection"] = {
        "placeholders": sorted(set(re.findall(r"{{\s*(\w+)\s*}}", executable))),
        "operatingStatusRegistryPolicy": reg[identity].get("operating_status"),
        "runProofNote": reg[identity].get("run_proof_note"),
        "internalConstants": reg[identity].get("internal_constants", {}),
        "usesNumericEpoch": "EXTRACT(EPOCH" in executable,
        "usesEquipmentPartitions": bool(re.search(r"PARTITION BY[^\n]*equipment_id", executable)),
        "usesRunProofNullCorrelation": bool(
            re.search(r"rpx\.equipment_id\s*=\s*final\.equipment_id", executable)
        ),
        "coverageWarning": "Text flags locate review points only; they do not establish branch semantics or conformance.",
    }
    row["existingSourceReview"] = {
        "cluster": cluster_by_id[identity]["cluster"],
        "contract": cluster_by_id[identity]["sourceContract"],
        "physicalBindingReview": cluster_by_id[identity]["physicalBindingReview"],
    }
    row["openDecisions"] = [
        "Freeze independent per-ID seven-kind and boundary/control expectations before any oracle/candidate run.",
        "Review complete runner/classifier/proof/helper and SQL differences; static call index is not dynamic closure.",
        "Review source units and physical station/equipment ownership; never infer bindings from point names.",
    ]
    rows.append(row)
save("represented35.json", represented)
save("missing54.json", rows)
save("common-source-index.json", modules)
save("consulted-files.json", consulted)
summary = {
    "sourceCommit": COMMIT,
    "cardSnapshotHead": subprocess.check_output(
        ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True
    ).strip(),
    "registry": 89,
    "representedCards": 35,
    "missingCards": 54,
    "missingPandasRegistrations": sum(r["pandasRegistrationFound"] for r in rows),
    "missingSqlOnly": sum(not r["pandasRegistrationFound"] for r in rows),
    "additionsSinceHistorical33": ["OA-1", "CHW-1"],
    "clusterCounts": dict(sorted(Counter(r["semanticCluster"] for r in rows).items())),
    "consultedPinnedFiles": len(consulted),
    "commonSourceModules": len(modules),
    "status": "source-only; no new vectors, candidate evaluations, runtime claims, cards or capabilities",
}
save("summary.json", summary)
print(json.dumps(summary, indent=2))
