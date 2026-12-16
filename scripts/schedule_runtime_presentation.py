"""Read-only authored schedule diagrams and literal request artifacts."""

import json
import re
from pathlib import Path

from scripts.unitary_figures import diagram


def presentation(folder: Path, identifier: str, public_files: dict) -> dict:
    figures = []
    for name in ("equipment", "logic", "timing"):
        source = (folder / f"figures/{name}.mmd").read_text()
        lines = source.splitlines()
        if lines[0] == "sequenceDiagram":
            # A read-only ordered timeline retains every authored participant, note and message.
            nodes = [
                {"id": f"step{i}", "label": line.strip()}
                for i, line in enumerate(lines[1:])
                if line.strip()
            ]
            graph = {
                "nodes": nodes,
                "edges": [
                    {"from": left["id"], "to": right["id"]} for left, right in zip(nodes, nodes[1:])
                ],
            }
        else:
            declarations = {}
            edges = []
            for line in lines[1:]:
                match = re.fullmatch(r'\s*([A-Za-z][A-Za-z0-9_]*)\["([^"]+)"\]\s*', line)
                if match:
                    declarations[match[1]] = match[2]
                else:
                    edges.append(line)
            # Supply authored standalone declarations at their first referenced edge.
            for node_id, label in declarations.items():
                for i, edge in enumerate(edges):
                    if re.search(rf"\b{re.escape(node_id)}\b(?!\[)", edge):
                        edges[i] = re.sub(
                            rf"\b{re.escape(node_id)}\b(?!\[)",
                            lambda _: f'{node_id}["{label}"]',
                            edge,
                            count=1,
                        )
                        break
                else:
                    raise ValueError(f"Unconnected diagram declaration: {node_id}")
            normalized = re.sub(
                r'\[([^"\]][^\]]*)\]', lambda match: '["' + match[1] + '"]', "\n".join(edges)
            )
            graph = diagram(lines[0] + "\n" + normalized)
        public_files[f"{identifier}/figures/{name}.mmd"] = source.encode()
        figures.append({"id": name, "title": name.title(), "source": source, "graph": graph})
    vectors = []
    for request in sorted(folder.glob("vectors/*/request.json")):
        prefix = f"{identifier}/{request.parent.name}"
        for member in ("request.json", "expected.json", "authority.json"):
            public_files[f"{prefix}/{member}"] = (request.parent / member).read_bytes()
        vectors.append(
            {
                "id": request.parent.name,
                "requestJson": request.read_text(),
                "authority": json.loads((request.parent / "authority.json").read_bytes()),
                "url": f"vectors/{prefix}/request.json",
            }
        )
    return {"figures": figures, "vectors": vectors}
