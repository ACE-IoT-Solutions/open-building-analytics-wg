"""Presentation-only editor project export through the independently published converter."""

import argparse
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("directory", type=Path)
parser.add_argument("--cli", type=Path, required=True)
parser.add_argument("--out", type=Path, required=True)
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
seen = set()
for source in sorted(args.directory.glob("*.execution.jsonld")):
    identifier = source.name.removesuffix(".execution.jsonld").split("-", 1)[0]
    if identifier in seen:
        continue
    seen.add(identifier)
    plain = args.out / (identifier + ".graph.json")
    subprocess.run([str(args.cli), "convert", "--to", "json", str(source), str(plain)], check=True)
    graph = json.loads(plain.read_text())
    blocks = {b["name"]: b for b in graph["blocks"]}
    depths = dict.fromkeys(blocks, 0)
    edges = [
        (e["from_block"], e["to_block"])
        for e in graph["connections"]
        if e["from_block"] in blocks and e["to_block"] in blocks
    ]
    pending = set(blocks)
    while pending:
        ready = sorted(n for n in pending if all(a not in pending for a, b in edges if b == n))
        if not ready:
            raise ValueError("Unexpected graph-level feedback; no guessed layout")
        for name in ready:
            depths[name] = max([depths[a] + 1 for a, b in edges if b == name] + [0])
            pending.remove(name)
    # Match the current 280px host nodes and leave room for ports/equations.
    rows = {}
    layout = {}
    for name in blocks:
        column = depths[name]
        row = rows.get(column, 0)
        layout[name] = {"x": column * 400, "y": row * 300}
        rows[column] = row + 1
    project = {
        "version": 1,
        "name": identifier,
        "graph": graph,
        "scenario": {},
        "layout": layout,
    }
    (args.out / (identifier + ".project.json")).write_text(json.dumps(project, indent=2) + "\n")
print(f"{len(seen)} editor projects with explicit nonoverlapping elementary-block layout")
