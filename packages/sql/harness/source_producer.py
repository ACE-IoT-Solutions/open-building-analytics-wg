"""Ordinary source-SQL installed preparation and pre-legacy card routing."""

import hashlib
import json
import tomllib
from pathlib import Path

from packages.sql.harness import source_artifact, source_inputs, source_native
from packages.sql.harness.source_installed import Installed


def prepare(root, selected, args):
    cards = [card for card in selected if source_native.selected(card)]
    if not cards:
        return None
    phases = set()
    for slug in source_inputs.SLUGS:
        card = json.loads((Path(root) / "rules/openfdd" / slug / "card.yaml").read_bytes())
        capability = card["implementations"]["sql"]
        if capability.get("status") == "not_implemented" and capability.get("path") is None:
            phases.add("default")
        elif capability.get("status") == "implemented":
            phases.add("production")
        else:
            raise ValueError("Unknown source SQL capability phase")
    if phases == {"default"}:
        if len(cards) == len(selected):
            raise NotImplementedError("Selected native source SQL is unavailable")
        return None
    if phases != {"production"}:
        raise ValueError("Source SQL requires exact all-twelve phase")
    from scripts.source_sql_schema import metadata_phase

    if metadata_phase(root) != "proposed":
        raise ValueError("Production requires coherent reviewed SQL metadata")
    if not args.source_python or not args.source_projection or not args.source_projection_sha256:
        raise ValueError(
            "Source SQL requires explicit installed Python and reviewed current projection"
        )
    raw = Path(args.source_projection).read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.source_projection_sha256:
        raise ValueError("Reviewed current-source projection hash differs")
    projection = json.loads(raw)
    source_inputs.verify(root, projection)
    prefix = Path(str(args.out) + ".source-first")
    if args.out.exists() or prefix.exists():
        raise FileExistsError("Refuse source SQL report or raw output prefix")
    prefix.mkdir(parents=True)
    project_version = tomllib.loads(
        (Path(root) / "packages/sql/source-pyproject.toml").read_text()
    )["project"]["version"]
    evidence = source_artifact.inspect(
        args.source_python,
        projection_sha=args.source_projection_sha256,
        source_commit=projection["sourceCommit"],
        project_version=project_version,
        phase="production",
        observation=prefix / "installed",
        cwd=prefix,
    )
    return Installed(
        python=args.source_python,
        evidence=evidence,
        engine=args.engine,
        dsn=args.dsn,
        output=prefix / "cases",
    )


def run_rule(installed, root, card, out, runtime):
    if installed is None:
        raise NotImplementedError("Missing inspected native source SQL artifact")
    sidecar = Path(str(out) + ".source-first") / "actual-bodies.jsonl"
    # An existing same-campaign stream is append-only; per-case directories remain exclusive.
    with sidecar.open("a") as stream:
        return installed.run_rule(root, card, stream, runtime)
