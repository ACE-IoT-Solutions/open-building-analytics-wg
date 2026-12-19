"""SOURCE-ONLY actual-consumer freeze; no SDK imports or evaluations."""

import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "sensor-current-root-metadata-preflight2-precall-20261218"


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    previous = json.loads((PREVIOUS / "_generated/plan.json").read_bytes())
    inputs = dict(previous["inputs"])
    corrected = Path(previous["target"])
    for path in [
        PREVIOUS / "_generated/plan.json",
        PREVIOUS / "_generated/launch.json",
        corrected / "context-after.json",
        corrected / "context-complete.json",
        corrected / "preflight2-first/actual-first.json",
        corrected / "preflight2-first/complete.json",
        *sorted((corrected / "preflight2-first/digests").glob("*.json")),
        *sorted(HERE.glob("*.py")),
    ]:
        inputs[str(path)] = pin(path)
    for name, row in inputs.items():
        assert pin(Path(name)) == row
    for path in HERE.glob("*.py"):
        compile(path.read_bytes(), str(path), "exec")
    python = previous["commands"]["preflight"][0]
    selectors = list(previous["consumers"])
    plan = {
        "status": "SCIENTIFIC_CONSUMERS_HELD_UNTIL_ROOT_SOURCE_REVIEW_AND_GO",
        "rootHead": previous["rootHead"],
        "runtimeRoot": previous["runtimeRoot"],
        "context": str(corrected / "context"),
        "contextBaseline": str(corrected / "context-after.json"),
        "metadataComplete": str(corrected / "preflight2-first/complete.json"),
        "target": "/tmp/oba-current-root-authenticated-consumers-first-20261218",
        "environment": previous["environment"],
        "consumers": previous["consumers"],
        "inputs": inputs,
        "commands": {
            name: [
                python,
                "-P",
                "-S",
                "-B",
                str(HERE / "consumer_observer.py"),
                "--selector",
                name,
                "--go",
                "ROOT_REVIEWED_CURRENT_CORRECTED_CONSUMER",
            ]
            for name in selectors
        },
        "qualificationScope": "Fresh current-code 97/3405 and four profiles441 under explicit Source4 authenticated runtime; no lock adoption or report promotion",
    }
    raw = (json.dumps(plan, indent=2) + "\n").encode()
    (HERE / "_generated/plan.json").write_bytes(raw)
    sha = hashlib.sha256(raw).hexdigest()
    launch = {
        "status": "ALL_UNEXECUTED_REQUIRES_ROOT_GO",
        "planSha256": sha,
        "environment": previous["environment"],
        "commands": {
            name: [
                python,
                "-P",
                "-S",
                "-B",
                str(HERE / "execute_consumer.py"),
                "--selector",
                name,
                "--plan-sha256",
                sha,
                "--out",
                f"/tmp/oba-current-root-authenticated-consumer-{name}-outer-first-20261218",
            ]
            for name in selectors
        },
    }
    (HERE / "_generated/launch.json").write_text(json.dumps(launch, indent=2) + "\n")
    # Source routes without importing either caller or callee.
    namespace = ast.parse((HERE / "observer_core.py").read_bytes())
    public = next(
        ast.literal_eval(n.value)
        for n in namespace.body
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "PUBLIC" for t in n.targets)
    )
    site = corrected / "context/.installed/wheel"
    routes = []
    for module, function in sorted(public):
        path = site / (module.replace(".", "/") + ".py")
        if not path.is_file():
            path = site / module.replace(".", "/") / "__init__.py"
        tree = ast.parse(path.read_bytes())
        definitions = [
            n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == function
        ]
        assert len(definitions) == 1
        routes.append(
            {
                "module": module,
                "function": function,
                "path": str(path),
                "line": definitions[0].lineno,
                **pin(path),
            }
        )
    (HERE / "_generated/public-routes.json").write_text(json.dumps(routes, indent=2) + "\n")
    print(
        json.dumps(
            {
                "plan": sha,
                "launch": pin(HERE / "_generated/launch.json"),
                "publicRoutes": len(routes),
            }
        )
    )


if __name__ == "__main__":
    main()
