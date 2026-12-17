"""Copy only immutable declarative metadata/TZif data, never numerical source or expectations."""

from pathlib import Path
import hashlib
import json
import subprocess
import shutil

repo = Path(__file__).resolve().parents[3]
target = repo / "packages/r/inst/aircx"
target.mkdir(exist_ok=True)
base = "2f750d871fd7751e94fec43702b3082dc15d5e34"


def read(name: str) -> bytes:
    return subprocess.check_output(["git", "show", base + ":" + name], cwd=repo)


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


conditions = {}
source_pins = {}
fields = [
    "conditionId",
    "groupId",
    "collectorIds",
    "resultKind",
    "parameterNames",
    "bindingConditionalParameters",
    "defaultOverridesByGroup",
    "namedComponentOrder",
    "sourceUnitMetrics",
    "companionOrder",
]
registry = json.loads(read("spec/aircx/registry.json"))
for item in registry["conditions"]:
    name = "spec/aircx/" + item["path"]
    raw = read(name)
    condition = json.loads(raw)
    source_pins[name] = sha(raw)
    conditions[item["conditionId"]] = {key: condition[key] for key in fields}
parameters = {}
for part in ["definitions-1.json", "definitions-2.json", "definitions-3.json"]:
    name = "spec/aircx/parameters/" + part
    raw = read(name)
    source_pins[name] = sha(raw)
    for key, value in json.loads(raw).items():
        assert key not in parameters
        parameters[key] = {
            field: value[field]
            for field in [
                "sourceDefault",
                "sourceUnit",
                "canonicalUnit",
                "schemaBounds",
            ]
        }
for name, value in [("conditions.json", conditions), ("parameters.json", parameters)]:
    p = target / "_generated" / name
    p.write_text(json.dumps(value, ensure_ascii=True, indent=2) + "\n")
old = json.loads(
    subprocess.check_output(
        [
            "git",
            "show",
            "8db42971:docs/evidence/aircx-r-native-20261216/_generated/calendar-data-inventory.json",
        ],
        cwd=repo,
    )
)
zone = Path(
    "/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/lib/python3.13/site-packages/tzdata/zoneinfo"
)
for key, pin in old["resources"].items():
    raw = (zone / key).read_bytes()
    assert len(raw) == pin["bytes"] and sha(raw) == pin["sha256"]
    p = target / "tzif" / key
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(raw)
license_base = zone.parent.parent / "tzdata-2025.2.dist-info/licenses"
for p in license_base.rglob("*"):
    if p.is_file():
        dest = target / "licenses" / p.relative_to(license_base)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dest)
files = {
    str(p.relative_to(target)): {
        "sha256": sha(p.read_bytes()),
        "bytes": p.stat().st_size,
    }
    for p in sorted(target.rglob("*"))
    if p.is_file() and p.name != "manifest.json"
}
manifest = {
    "formatVersion": 1,
    "profileId": "oba-aircx-pnnl27338-corrected-v1",
    "source": base,
    "sourcePins": source_pins,
    "timezoneVersion": "IANA2025b/tzdata2025.2",
    "zones": sorted(old["resources"]),
    "files": files,
}
p = target / "_generated/manifest.json"
p.write_text(json.dumps(manifest, ensure_ascii=True, indent=2) + "\n")
print(
    "Declarative conditions",
    len(conditions),
    "parameters",
    len(parameters),
    "fullTZif",
    len(old["resources"]),
    "manifestSHA",
    sha(p.read_bytes()),
)
