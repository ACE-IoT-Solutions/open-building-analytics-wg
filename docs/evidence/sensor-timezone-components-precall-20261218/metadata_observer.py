"""NEW provider metadata for the previously qualified normal NY component only."""

import hashlib
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import sys

context = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2])
out.mkdir(exist_ok=False)
assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
assert sys.flags.hash_randomization == 0
sys.path.insert(0, str(context / "dependencies"))
opened = []


def audit(event, args):
    if event == "open" and isinstance(args[0], (str, bytes)):
        path = os.fsdecode(args[0])
        if "zoneinfo" in path or "tzdata" in path:
            opened.append(path)
    if event.startswith(("socket.", "subprocess.", "os.system")):
        raise RuntimeError("No network or child processes in metadata observer")


sys.addaudithook(audit)
import numpy as np  # noqa: E402 — pin dependency path and audit before imports
import pandas as pd  # noqa: E402
import zoneinfo  # noqa: E402
import zoneinfo._tzpath as tzpath  # noqa: E402

# Exact carrier construction: ticks are naive-local storage, not UTC input.
values = np.array([1767225600000000000], dtype="int64").view("datetime64[ns]")
index = pd.DatetimeIndex(values, tz="America/New_York")
tz = index.tz
opened_at_constructor = list(opened)


def file_record(path):
    p = Path(path)
    return dict(
        path=str(p),
        resolved=str(p.resolve()),
        symlink=p.is_symlink(),
        bytes=p.stat().st_size,
        sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
    )


versions = {}
for name in ["pandas", "numpy", "python-dateutil", "pytz", "tzdata"]:
    try:
        dist = metadata.distribution(name)
        versions[name] = dict(version=dist.version, location=str(dist.locate_file("")))
    except metadata.PackageNotFoundError:
        versions[name] = None
selected_candidates = {}
for name in ["America/New_York", "US/Eastern"]:
    host = tzpath.find_tzfile(name)
    paths = [Path(host)] if host else []
    paths += [
        context / "dependencies" / package / "zoneinfo" / name for package in ["tzdata", "pytz"]
    ]
    selected_candidates[name] = [file_record(p) for p in paths if p.is_file()]
packages = {}
for package in ["tzdata", "pytz"]:
    root = context / "dependencies" / package / "zoneinfo"
    if root.is_dir():
        packages[package] = [
            dict(relative=str(p.relative_to(root)), **file_record(p))
            for p in sorted(root.rglob("*"))
            if p.is_file() and p.read_bytes()[:4] == b"TZif"
        ]
modules = []
for name, module in sorted(sys.modules.items()):
    path = getattr(module, "__file__", None)
    if path and Path(path).is_file():
        modules.append(dict(module=name, **file_record(path)))
assert not any(
    name == "open_fdd" or name.startswith("open_fdd.") or name.startswith("open_building_analytics")
    for name in sys.modules
)
record = dict(
    scope="NEW component/provider/data metadata, not historical124 provenance or timezone-domain qualification",
    environment=dict(os.environ),
    flags={
        name: getattr(sys.flags, name)
        for name in [
            "safe_path",
            "no_site",
            "dont_write_bytecode",
            "hash_randomization",
            "ignore_environment",
        ]
    },
    python=sys.version,
    executable=file_record(sys.executable),
    context=str(context),
    versions=versions,
    sysPath=list(sys.path),
    zoneinfoTZPATH=list(zoneinfo.TZPATH),
    provider=dict(
        module=type(tz).__module__,
        name=type(tz).__qualname__,
        key=getattr(tz, "key", None),
        zone=getattr(tz, "zone", None),
        rendered=str(tz),
    ),
    component=dict(
        callerZone="America/New_York",
        callerNaiveTicks=["1767225600000000000"],
        actualUTCTicks=[str(int(v)) for v in index.asi8],
        unit=index.unit,
        dtype=str(index.dtype),
    ),
    openAuditThroughConstructor=opened_at_constructor,
    candidateLookupFiles=selected_candidates,
    provenanceCaveat="Lookup candidates are not proof of selected bytes unless correlated with observed file-open records; no historical reattribution",
    packagedTZifInventory=packages,
    importedModuleFiles=modules,
    detectorCalls=0,
    additionalDSTAliasFixedOffsetCalls=0,
)
(out / "metadata.json").write_text(json.dumps(record, indent=2) + "\n")
print(
    json.dumps(
        dict(
            scope=record["scope"],
            provider=record["provider"],
            versions=versions,
            actualUTCTicks=record["component"]["actualUTCTicks"],
            packagedTZifCounts={k: len(v) for k, v in packages.items()},
            sha256=hashlib.sha256((out / "metadata.json").read_bytes()).hexdigest(),
        )
    )
)
