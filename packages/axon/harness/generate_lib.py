"""Generate trusted card bindings/Xeto metadata; numerical Axon bodies stay handwritten."""

import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.harness.run import (  # noqa: E402
    REPOSITORY,
    ROOT,
    RULES,
    SOURCES,
    config,
    parameters,
)

FUNCTION = re.compile(r"^([A-Za-z][A-Za-z0-9]*):\s*\(([^)]*)\)\s*=>", re.M)


def generated(repository, *, apar_repository=None):
    if apar_repository is None:
        apar_repository = repository
    declarations = []
    public = {}
    bindings = "// Generated canonical card data only; no predicate or stage expressions.\n"
    for folder, function in RULES.values():
        card = json.loads((repository / "rules" / folder / "card.yaml").read_text())
        public[function] = card
        bindings += function + "Binding: () => {params: " + parameters(card, {})
        bindings += ", config: " + config(card) + "}\n"
    for source_name in SOURCES:
        source = (
            bindings
            if source_name == "generated/bindings"
            else (ROOT / "packages/axon/src" / (source_name + ".axon")).read_text()
        )
        matches = list(FUNCTION.finditer(source))
        for i, match in enumerate(matches):
            name, params = match.group(1, 2)
            body = source[
                match.end() : matches[i + 1].start() if i + 1 < len(matches) else len(source)
            ].strip()
            body = body.split("\n// Original OBA", 1)[0].strip()
            body = body.split("\n// Keep one left-boundary", 1)[0].strip()
            card = public.get(name)
            meta = ["axon: " + json.dumps(body, ensure_ascii=False)]
            if card:
                meta += [
                    "doc: " + json.dumps(card["summary"], ensure_ascii=False),
                    "obaRuleId: " + json.dumps(card["id"]),
                    "obaParametersJson: "
                    + json.dumps(json.dumps(card["parameters"], ensure_ascii=False)),
                    "obaPipelineJson: "
                    + json.dumps(json.dumps(card["pipeline"], ensure_ascii=False)),
                    "obaRolesJson: " + json.dumps(json.dumps(card["roles"], ensure_ascii=False)),
                ]
            else:
                meta.append("nodoc")
            args = [p.strip() for p in params.split(",") if p.strip()]
            types = {"history": "Grid", "overrides": "Dict"} if card else {}
            returns = "Grid" if card else "Dict" if name.endswith("Binding") else "Obj?"
            signature = ", ".join(
                [p + ": " + types.get(p, "Obj?") for p in args] + ["returns: " + returns]
            )
            declarations.append(
                "  " + name + ": Func <\n    " + "\n    ".join(meta) + "\n  > { " + signature + " }"
            )
    from packages.axon.harness.source_metadata import declarations as source_declarations

    declarations.extend(source_declarations())
    from packages.axon.harness.apar_metadata import declarations as apar_declarations

    declarations.extend(apar_declarations(apar_repository))
    functions = (
        "// Generated metadata; numerical bodies originate in handwritten Axon.\n+Funcs {\n"
        + "\n\n".join(declarations)
        + "\n}\n"
    )
    return {
        ROOT / "packages/axon/src/generated/bindings.axon": bindings,
        ROOT / "packages/axon/src/xeto/aceiot.oba/funcs.xeto": functions,
        ROOT / "packages/axon/src/xeto/aceiot.oba/LICENSE": (
            ROOT / "packages/axon/LICENSE"
        ).read_text(),
        ROOT / "packages/axon/src/xeto/aceiot.oba/NOTICE": (
            ROOT / "packages/axon/NOTICE"
        ).read_text(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for target, content in generated(args.repository).items():
        if args.check:
            if not target.exists() or target.read_text() != content:
                raise SystemExit("Xeto function/card binding metadata drift: " + str(target))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)


if __name__ == "__main__":
    main()
