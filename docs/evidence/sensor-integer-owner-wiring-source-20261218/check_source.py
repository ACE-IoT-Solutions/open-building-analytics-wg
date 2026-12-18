"""AST/hash/compile-only closure; never import native modules or call helpers."""

import ast
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = Path("packages/python/src/open_building_analytics/sensor_sweeps")


class Inverse(ast.NodeTransformer):
    def visit_Call(self, node):
        name = ast.unparse(node.func)
        if name == "int.__new__" and len(node.args) == 2 and isinstance(node.args[1], ast.Call):
            assert ast.unparse(node.args[1].func) == "parse_integer"
            node.args[1] = node.args[1].args[0]
        if name == "integer_text" and isinstance(node.args[0], ast.IfExp):
            node.args = [ast.Name(id="value", ctx=ast.Load())]
        node = self.generic_visit(node)
        if name in {"parse_integer", "integer_text", "source_text"}:
            node.func = ast.Name(id="int" if name == "parse_integer" else "str", ctx=ast.Load())
        elif name == "json_text":
            node.func = ast.Attribute(
                value=ast.Name(id="json", ctx=ast.Load()), attr="dumps", ctx=ast.Load()
            )
        return node

    def visit_FormattedValue(self, node):
        if isinstance(node.value, ast.Call) and ast.unparse(node.value.func) == "source_repr":
            node.value = node.value.args[0]
            node.conversion = ord("r")
        return self.generic_visit(node)


def normalized(tree, filename):
    tree.body = [
        node
        for node in tree.body
        if not (isinstance(node, ast.ImportFrom) and node.module in {"integers", "text"})
        and not (isinstance(node, ast.FunctionDef) and node.name == "encode_result_json")
    ]
    tree = Inverse().visit(tree)
    if filename == "parameters.py":
        tree.body.insert(2, ast.parse("import json").body[0])
    return ast.dump(tree, include_attributes=False)


def main():
    before = json.loads((HERE / "_generated/before.json").read_bytes())
    modified, unchanged, inverse = {}, [], []
    for name, row in before["nativeFiles"].items():
        path = Path(name)
        raw = path.read_bytes()
        prior = HERE / "_generated/before" / path.relative_to(BASE)
        assert hashlib.sha256(prior.read_bytes()).hexdigest() == row["sha256"]
        digest = hashlib.sha256(raw).hexdigest()
        if digest == row["sha256"]:
            unchanged.append(name)
        else:
            assert path.suffix == ".py"
            assert normalized(ast.parse(raw), path.name) == ast.dump(
                ast.parse(prior.read_bytes()), include_attributes=False
            ), name
            modified[name] = {"before": row["sha256"], "after": digest, "bytes": len(raw)}
            inverse.append(name)
    primitive = HERE / "_generated/reviewed-primitives/primitives_proposed.py"
    lhs, rhs = ast.parse(primitive.read_bytes()), ast.parse((BASE / "integers.py").read_bytes())
    lhs.body.pop(0)
    rhs.body.pop(0)
    assert ast.dump(lhs, include_attributes=False) == ast.dump(rhs, include_attributes=False)
    compiled = []
    for path in BASE.glob("*.py"):
        compile(path.read_bytes(), str(path), "exec")
        compiled.append(str(path))
    assert not any(
        name == "pandas" or name == "numpy" or name.startswith("open_building_analytics")
        for name in sys.modules
    )
    receipt = {
        "scope": "SOURCE_ONLY_AST_HASH_COMPILE_NO_EXECUTION",
        "compiler": {
            "executable": sys.executable,
            "version": sys.version,
            "integerLimit": sys.get_int_max_str_digits(),
        },
        "modifiedBeforeFiles": modified,
        "unchangedBeforeFiles": unchanged,
        "newFiles": [str(BASE / name) for name in ["integers.py", "text.py"]],
        "inverseASTExact": inverse,
        "reviewedPrimitiveBodyASTExact": True,
        "compiledWithoutExecution": len(compiled),
        "helperOrNativeImports": 0,
        "scientificCalls": 0,
        "newMetadataRepresentationOwner": "UNEXECUTED_REQUIRES_INDEPENDENT_CONTROLS",
        "nativeSourceIndex": "UNCHANGED_DATED_INDEX_NOT_REGENERATED_OR_QUALIFIED_FOR_THIS_CODE",
    }
    (HERE / "_generated/source-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(
        json.dumps(
            {"modified": len(modified), "unchanged": len(unchanged), "compiled": len(compiled)}
        )
    )


if __name__ == "__main__":
    main()
