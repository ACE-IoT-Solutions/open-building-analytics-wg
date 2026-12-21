"""Publish class requirements independently of source columns and cohort carriers."""

from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import RDF, RDFS, SH

from scripts.kb.brick_extension import expand, compile_extension, read_typed
from scripts.kb.role_map import read_mapping, validate_map

B = Namespace("https://brickschema.org/schema/Brick#")
P = Namespace("urn:oba:ontology:draft:input:")


class PointRequirements:
    def __init__(self, root: Path, graph: Graph):
        self.root = root
        self.mapping = read_mapping(root)
        # Reuse the same authored extension classes and validation as KG1.
        extension = read_typed(root, "brick-extensions.yaml", "brick-extensions.schema.json")
        self.graph = graph + compile_extension(extension, graph)
        result = validate_map(root, self.mapping, self.graph)
        if result["errors"]:
            raise ValueError("Invalid point requirement map: " + "; ".join(result["errors"]))
        self.rows = {}
        self.classes = {}
        for row in self.mapping["mappings"]:
            member = row.get("observation", {}).get("member")
            binding = member or row
            if "pointClass" not in binding:
                continue
            point = expand(binding["pointClass"], self.mapping["namespace"])
            # Keep an alias's canonical class identity.
            canonical = next(iter(self.graph.objects(point, B.aliasOf)), point)
            label = next(iter(self.graph.objects(canonical, RDFS.label)), None)
            label = str(label or str(canonical).split("#")[-1].split(":")[-1].replace("_", " "))
            owner = binding.get("equipmentClass", binding.get("locationClass"))
            requirement = {
                "role": row["currentName"],
                "pointClass": str(canonical),
                "label": label,
                "ownerClass": str(expand(owner, self.mapping["namespace"])),
                "equipmentPath": [
                    {
                        "relation": str(expand(step["relation"], self.mapping["namespace"])),
                        "class": str(expand(step["class"], self.mapping["namespace"])),
                    }
                    for step in binding["equipmentPath"]
                ],
                "collection": bool(member),
                "completeMembershipRequired": bool(member),
                "shape": str(P[row["currentName"]]),
                "reviewState": self.mapping["reviewState"],
                "bindingGaps": row.get("bindingGaps", []),
            }
            self.rows[row["currentName"]] = requirement
            self.classes.setdefault(
                str(canonical), {"id": str(canonical), "label": label, "sourceRoles": []}
            )["sourceRoles"].append(row["currentName"])

    def for_roles(self, roles):
        return [self.rows[name] for name in roles if name in self.rows]

    def vocabulary(self):
        return sorted(self.classes.values(), key=lambda row: (row["label"], row["id"]))

    def turtle(self):
        graph = Graph()
        graph.bind("sh", SH)
        graph.bind("brick", B)
        for row in self.rows.values():
            shape = URIRef(row["shape"])
            member_shape = BNode() if row["collection"] else shape
            graph.add((shape, RDF.type, SH.NodeShape))
            graph.add((shape, RDFS.label, Literal(row["role"])))
            if row["collection"]:
                prop, path, rest = BNode(), BNode(), BNode()
                graph.add((shape, SH.property, prop))
                Collection(graph, path, [rest, RDF.first])
                graph.add((rest, SH.zeroOrMorePath, RDF.rest))
                graph.add((prop, SH.path, path))
                graph.add((prop, SH.minCount, Literal(1)))
                graph.add((prop, SH.node, member_shape))
            graph.add((member_shape, RDF.type, SH.NodeShape))
            graph.add((member_shape, URIRef(str(SH) + "class"), URIRef(row["pointClass"])))
            chain = [
                (
                    B.hasPoint,
                    row["equipmentPath"][-1]["class"]
                    if row["equipmentPath"]
                    else row["ownerClass"],
                )
            ]
            for index in range(len(row["equipmentPath"]) - 1, -1, -1):
                step = row["equipmentPath"][index]
                previous = row["equipmentPath"][index - 1]["class"] if index else row["ownerClass"]
                chain.append((URIRef(step["relation"]), previous))
            current = member_shape
            for relation, owner in chain:
                prop, inverse, owner_shape = BNode(), BNode(), BNode()
                graph.add((current, SH.property, prop))
                graph.add((prop, SH.path, inverse))
                graph.add((inverse, SH.inversePath, relation))
                graph.add((prop, SH.qualifiedMinCount, Literal(1)))
                graph.add((prop, SH.qualifiedValueShape, owner_shape))
                graph.add((owner_shape, URIRef(str(SH) + "class"), URIRef(owner)))
                current = owner_shape
        return graph.serialize(format="turtle").rstrip() + "\n"
