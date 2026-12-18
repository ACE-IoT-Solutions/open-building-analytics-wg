"""Source/JSON-only lineage check; no actor, helper or library execution."""

import ast
import difflib
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree(path):
    return ast.parse(path.read_bytes())


def main():
    origins = json.loads((HERE / "actor-origins.json").read_bytes())
    result = {}
    for name in [
        "public_actor.py",
        "campaign.py",
        "hand_compare.py",
        "gate_variants.py",
        "duration_actor.py",
    ]:
        assert digest(HERE / "actors" / name) == origins[name]["sha256"], name
        result[name] = "BYTE_EXACT_QUALIFIED_SOURCE"
    before = Path(origins["control_actor.py"]["origin"])
    after = HERE / "actors/control_actor.py"
    source = after.read_text()
    new_hash = digest(HERE / "_generated/static-atomic-controls.json")
    old_hash = "c92b11a76b37dea815e5f25e47b70024d12628ffa62bbc2037f5341835c05fcd"
    assert source.count(new_hash) == 1
    assert source.replace(new_hash, old_hash) == before.read_text()
    result["control_actor.py"] = "EXACT_SELECTION_HASH_ONLY_INVERSE"
    before = Path(origins["gate_actor.py"]["origin"])
    old_tree = tree(before)
    new_tree = tree(HERE / "actors/gate_actor.py")
    function = next(
        node for node in new_tree.body if isinstance(node, ast.FunctionDef) and node.name == "main"
    )
    branches = [node for node in function.body if isinstance(node, ast.If)]
    assert len(branches) == 1
    branch = branches[0]
    assert ast.dump(branch.test) == ast.dump(
        ast.parse('args.fixture == "registered-positive"', mode="eval").body
    )
    assert len(branch.body) == 2 and len(branch.orelse) == 1
    position = function.body.index(branch)
    function.body[position : position + 1] = branch.body
    assert ast.dump(new_tree) == ast.dump(old_tree)
    result["gate_actor.py"] = "AST_EXACT_REGISTERED_BRANCH_AND_REMAINDER"
    controls = json.loads((HERE / "_generated/static-atomic-controls.json").read_bytes())
    original = json.loads(
        Path(
            "/tmp/oba-sensor-public-controls-precall-corrected2-20261218/MANIFEST.json"
        ).read_bytes()
    )
    late = json.loads(
        Path(
            "/tmp/oba-sensor-public-atomic-supplement1-precall-20261218/MANIFEST.json"
        ).read_bytes()
    )
    static = [row for row in original["cases"] if row["detectorFramesExpected"] == 0]
    atomic = [row for row in original["cases"] if row["detectorFramesExpected"] != 0]
    assert len(static) == 128 and len(atomic) == 4 and len(late["cases"]) == 1
    assert controls["cases"] == static + atomic[:3] + late["cases"]
    assert controls["excludedHistoricalCounterFailure"] == atomic[3]["id"]
    assert len({row["id"] for row in controls["cases"]}) == 132
    result["controls"] = {
        "static": 128,
        "originalAtomic": 3,
        "approvedLate": 1,
        "originalFourthExcluded": atomic[3]["id"],
    }
    generated = HERE / "_generated"
    for name in ["gate_actor.py", "control_actor.py"]:
        before = Path(origins[name]["origin"])
        after = HERE / "actors" / name
        (generated / (name + ".patch")).write_text(
            "".join(
                difflib.unified_diff(
                    before.read_text().splitlines(True),
                    after.read_text().splitlines(True),
                    fromfile="qualified/" + name,
                    tofile="proposed/" + name,
                )
            )
        )
    result["scope"] = "SOURCE_AND_LITERAL_DATA_ONLY_NO_RUNTIME_CALLS"
    (generated / "lineage-receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
