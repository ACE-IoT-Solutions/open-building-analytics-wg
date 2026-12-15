"""Project the bounded original unitary Mermaid diagrams into read-only graph data."""

import re
from typing import Any

NODE = r'([A-Za-z][A-Za-z0-9_]*)(?:\["([^"]+)"\]|\{"([^"]+)"\})?'
EDGE = re.compile(rf"\s*{NODE}\s+-->(?:\|([^|]+)\|)?\s*{NODE}\s*")


def diagram(text):
    lines = text.splitlines()
    if not lines or lines[0] not in {"flowchart LR", "flowchart TD"}:
        raise ValueError("Unsupported unitary diagram header")
    nodes, edges = {}, []
    for line in lines[1:]:
        if not line.strip():
            continue
        match = EDGE.fullmatch(line)
        if not match:
            raise ValueError("Unsupported unitary diagram syntax")
        source, source_box, source_diamond, branch, target, target_box, target_diamond = (
            match.groups()
        )
        for name, label in [
            (source, source_box or source_diamond),
            (target, target_box or target_diamond),
        ]:
            if label is not None:
                if name in nodes and nodes[name] != label:
                    raise ValueError("Conflicting unitary diagram node labels")
                nodes[name] = label
        if branch:
            identifier = f"branch{len(edges)}"
            nodes[identifier] = branch
            edges.extend([{"from": source, "to": identifier}, {"from": identifier, "to": target}])
        else:
            edges.append({"from": source, "to": target})
    if len(nodes) > 64 or len(edges) > 128:
        raise ValueError("Unitary teaching diagram exceeds bounded syntax")
    if any(e["from"] not in nodes or e["to"] not in nodes for e in edges):
        raise ValueError("Unitary diagram references an undefined label")
    visiting, complete = set(), set()

    def visit(name):
        if name in visiting:
            raise ValueError("Unitary teaching diagrams must be acyclic")
        if name in complete:
            return
        visiting.add(name)
        for edge in edges:
            if edge["from"] == name:
                visit(edge["to"])
        visiting.remove(name)
        complete.add(name)

    for name in nodes:
        visit(name)
    return {"nodes": [{"id": k, "label": v} for k, v in nodes.items()], "edges": edges}


def teaching_figures(folder) -> list[dict[str, Any]]:
    return [
        {
            "id": name,
            "title": title,
            "source": (folder / f"{name}.mmd").read_text(),
            "graph": diagram((folder / f"{name}.mmd").read_text()),
        }
        for name, title in [
            ("physical", "Qualified physical measurements"),
            ("applicability", "Structural and operating-state applicability"),
            ("processing", "Independent evidence and alarm reporting"),
        ]
    ]
