"""Recover root parameter qualifiers from published raw Modelica AST, never a card/CXF oracle.

The bounded adapter supports the emitted single-block, primitive-parameter profile.
It adds only S231:isFinal metadata and refuses ambiguous or conflicting input.
"""

from copy import deepcopy

S231 = "http://data.ashrae.org/S231#"
PROFILE = "oba-modelica-final-ast-v1"


def parameter_flags(raw):
    """Read declaration flags only; comments/string literals have no authority."""
    definitions = raw.get("final_class_definitions")
    if not isinstance(definitions, list) or len(definitions) != 1:
        raise ValueError("Expected exactly one raw Modelica root class")
    top = definitions[0]
    if top.get("is_final") is not False:
        raise ValueError("Unsupported final/ambiguous root class")
    definition = top.get("class_definition", {})
    if definition.get("encapsulated") is not False or definition.get("class_prefixes") != "block":
        raise ValueError("Expected bounded non-encapsulated block syntax")
    body = definition.get("class_specifier", {}).get("long_class_specifier", {})
    name = body.get("identifier")
    if not isinstance(name, str) or not name or not name.isascii() or not name.isidentifier():
        raise ValueError("Invalid root block identifier")
    elements = body.get("composition", {}).get("element_list", {}).get("elements")
    if not isinstance(elements, list):
        raise ValueError("Missing root element declarations")
    flags = {}
    for element in elements:
        if not isinstance(element, dict):
            raise ValueError("Malformed root declaration")
        clause = element.get("component_clause")
        if not isinstance(clause, dict):
            raise ValueError("Unsupported non-component root declaration")
        if clause.get("type_prefix") != "parameter":
            if element.get("is_final") is not False:
                raise ValueError("Unsupported final non-parameter declaration")
            continue
        if type(element.get("is_final")) is not bool:
            raise ValueError("Parameter is_final must be an explicit Boolean")
        if any(
            element.get(key) is not False for key in ("redeclare", "inner", "outer", "replaceable")
        ):
            raise ValueError("Unsupported parameter redeclaration/placement")
        parts = clause.get("type_specifier", {}).get("name", {}).get("name_parts")
        if (
            not isinstance(parts, list)
            or len(parts) != 1
            or parts[0].get("dot_op") is not False
            or parts[0].get("identifier") not in {"Real", "Integer", "Boolean"}
        ):
            raise ValueError("Unsupported non-primitive parameter type")
        declarations = clause.get("component_list", {}).get("component_declaration_list")
        if not isinstance(declarations, list) or len(declarations) != 1:
            raise ValueError("Expected one parameter per emitted declaration")
        parameter = declarations[0].get("declaration", {}).get("identifier")
        if (
            not isinstance(parameter, str)
            or not parameter
            or not parameter.isascii()
            or not parameter.isidentifier()
        ):
            raise ValueError("Invalid parameter identifier")
        if parameter in flags:
            raise ValueError("Duplicate raw parameter declaration: " + parameter)
        flags[parameter] = element["is_final"]
    if not flags:
        raise ValueError("No root parameters in supported profile")
    return name, flags


def recover(raw, bare_cxf):
    """Return a separate compatibility CXF using only actual parser AST and CXF.

    No expected graph, rule card, profile lock list or parameter-value heuristic
    is accepted. Both true and false qualifiers are recovered by declaration name.
    """
    name, flags = parameter_flags(raw)
    result = deepcopy(bare_cxf)
    context = result.get("@context")
    if not isinstance(context, dict) or context.get("S231") != S231:
        raise ValueError("Unsupported published CXF context")
    graph = result.get("@graph")
    if not isinstance(graph, list) or any(not isinstance(node, dict) for node in graph):
        raise ValueError("Malformed published CXF graph")
    identities = [node.get("@id") for node in graph]
    if any(not isinstance(identity, str) for identity in identities) or len(set(identities)) != len(
        identities
    ):
        raise ValueError("Missing/duplicate CXF node identity")
    roots = [node for node in graph if node.get("@type") == "S231:Block"]
    if len(roots) != 1:
        raise ValueError("Expected exactly one published CXF root block")
    root = roots[0]
    prefix = root["@id"]
    if ":" not in prefix or prefix.rsplit(":", 1)[-1] != name:
        raise ValueError("Modelica AST/CXF root name mismatch")
    declarations = root.get("S231:hasParameter")
    if not isinstance(declarations, list) or any(
        not isinstance(item, dict) or set(item) != {"@id"} for item in declarations
    ):
        raise ValueError("Malformed root parameter references")
    refs = [item["@id"] for item in declarations]
    if any(not isinstance(identity, str) for identity in refs) or len(set(refs)) != len(refs):
        raise ValueError("Missing/duplicate root parameter reference")
    nodes = {node["@id"]: node for node in graph}
    parameters = {}
    for identity in refs:
        if not identity.startswith(prefix + "."):
            raise ValueError("Parameter outside declared root scope")
        parameter = identity[len(prefix) + 1 :]
        node = nodes.get(identity)
        if node is None or node.get("@type") != "S231:Parameter":
            raise ValueError("Missing/mistyped published parameter node")
        if node.get("S231:label") != parameter:
            raise ValueError("Parameter label/identity mismatch")
        parameters[parameter] = node
    if set(parameters) != set(flags):
        raise ValueError("Modelica AST/CXF parameter inventory differs")
    for parameter, final in flags.items():
        node = parameters[parameter]
        if "S231:isFinal" in node and (
            type(node["S231:isFinal"]) is not bool or node["S231:isFinal"] is not final
        ):
            raise ValueError("Published final qualifier conflicts with raw AST: " + parameter)
        node["S231:isFinal"] = final
    return result
