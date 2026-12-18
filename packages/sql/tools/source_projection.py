"""Freeze committed source/card/resource projection data; no candidate or backend imports."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOTS = (
    "schedule_runtime",
    "economizer",
    "reset_trim",
    "source_batch",
    "source_clock",
    "source_numeric",
    "source_transport",
)
SLUGS = (
    "sched-1",
    "sched-247",
    "sched-motor-offhrs",
    "short-cycle",
    "reset-1",
    "trim-1",
    *("econ-" + str(i) for i in range(1, 7)),
)
WITNESS = "docs/plans/source-sql-admission-20261218/_generated"
PARAMETERS = "docs/evidence/openfdd-schedule-runtime-source-contract-20261215/parameters"
POLICY = (
    "packages/python/src/open_building_analytics/schedule_runtime/protocol/message-policy-v2.json"
)
PRIMITIVES = (
    "duckdb.sql",
    "postgres-parts.sql",
    "postgres-underflow.sql",
    "postgres-overflow.sql",
    "postgres-operations.sql",
    "README.md",
)
CONTROL_NAMES = (
    "spec/rule-card.schema.json",
    "scripts/source_sql_custody.py",
    "scripts/source_sql_schema.py",
    "docs/plans/source-sql-admission-20261218/_generated/schema-before.json.gz",
    "docs/plans/source-sql-admission-20261218/_generated/schema-proposed.json.gz",
    "packages/sql/tools/produce_source_artifact.py",
    "packages/sql/tools/source_projection.py",
    *(
        "packages/sql/harness/" + name + ".py"
        for name in (
            "source_artifact",
            "source_native",
            "source_cases",
            "source_installed",
            "source_inputs",
            "source_producer",
            "catalog",
            "catalog_constants",
            "run",
        )
    ),
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


def raw(root, commit, name):
    return git(root, "show", commit + ":" + name)


def listed(root, commit, prefix):
    return git(root, "ls-tree", "-r", "--name-only", commit, "--", prefix).decode().splitlines()


def make(root, source):
    commit = git(root, "rev-parse", source + "^{commit}").decode().strip()
    payload, resources, controls, cards = {}, {}, {}, {}
    for directory in ROOTS:
        for name in listed(root, commit, "packages/sql/" + directory + "/"):
            payload[name.removeprefix("packages/sql/")] = name
    for target, origin in (
        ("__init__.py", "source_init.py"),
        ("source_layout.py", "source_layout.py"),
        ("source_artifact.py", "source_artifact.py"),
    ):
        payload[target] = "packages/sql/" + origin
    for slug in SLUGS[:4]:
        resources["schedule_runtime/parameters/" + slug + ".json"] = (
            PARAMETERS + "/" + slug + ".json"
        )
    resources["schedule_runtime/protocol/message-policy-v2.json"] = POLICY
    resources["schedule_runtime/original-authority.json"] = (
        "conformance/schedule_runtime_authority.json"
    )
    for name in PRIMITIVES:
        resources["schedule_runtime/primitives/" + name] = (
            "packages/sql/unitary_fcu/primitives/" + name
        )
    controls["pyproject.toml"] = "packages/sql/source-pyproject.toml"
    controls["LICENSE"] = "LICENSE"
    controls["tools/cards-proposal.json"] = WITNESS + "/proposal.json"
    controls.update(
        {
            "tools/" + name.removeprefix("packages/sql/").replace("/", "_"): name
            for name in CONTROL_NAMES
        }
    )
    proposal = json.loads(raw(root, commit, WITNESS + "/proposal.json"))
    if {r["id"] for r in proposal["cards"]} != {"openfdd." + slug for slug in SLUGS} or len(
        proposal["cards"]
    ) != 12:
        raise ValueError("Reviewed twelve-card proposal membership differs")
    rows = {r["id"]: r for r in proposal["cards"]}
    for slug in SLUGS:
        selected = "openfdd." + slug
        row = rows[selected]
        origin = "rules/openfdd/" + slug + "/card.yaml"
        before, after = WITNESS + "/before/" + origin, WITNESS + "/after/" + origin
        if (
            row["path"] != origin
            or sha(raw(root, commit, before)) != row["before"]
            or sha(raw(root, commit, after)) != row["proposed"]
        ):
            raise ValueError("Reviewed raw card witness differs")
        cards[selected] = {
            "source": origin,
            "before": before,
            "proposed": after,
            "path": row["queryPath"],
            "images": {
                "default": row["before"],
                "private-positive": row["proposed"],
                "production": row["proposed"],
            },
        }
    origins = set(payload.values()) | set(resources.values()) | set(controls.values())
    origins.update(
        value[key] for value in cards.values() for key in ("source", "before", "proposed")
    )
    # Pin original vector bytes and the independent schedule anchor. The ordinary
    # source gate separately invokes the existing strict historic custody validators.
    authority = {}
    anchor_path = "conformance/schedule_runtime_authority.json"
    anchor = raw(root, commit, anchor_path)
    if sha(anchor) != "8b7ac80b6180bd2283f142be5d03fb661dbf3ad1fa49b326064b0e23b2f628be":
        raise ValueError("Independent schedule authority anchor differs")
    authority[anchor_path] = sha(anchor)
    for name, expected in json.loads(anchor).items():
        if sha(raw(root, commit, name)) != expected:
            raise ValueError("Independent schedule authority member differs")
        authority[name] = expected
    for slug in SLUGS[4:]:
        for name in listed(root, commit, "rules/openfdd/" + slug + "/vectors/"):
            authority[name] = sha(raw(root, commit, name))
    return {
        "version": 1,
        "sourceCommit": commit,
        "sourceFiles": {name: sha(raw(root, commit, name)) for name in sorted(origins)},
        "payload": payload,
        "resources": resources,
        "controls": controls,
        "cards": cards,
        "authority": dict(sorted(authority.items())),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError("Refuse existing projection output")
    value = make(args.root, args.source)
    body = json.dumps(value, ensure_ascii=True, indent=2).encode() + b"\n"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("xb") as stream:
        stream.write(body)
    print(json.dumps({"sourceCommit": value["sourceCommit"], "projectionSha256": sha(body)}))


if __name__ == "__main__":
    main()
