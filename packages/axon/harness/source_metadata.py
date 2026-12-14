"""Copy maintained Source bodies into declarations; no numerical translation or AST evaluation."""

import json
import re
from packages.axon.harness.source_transport import NATIVE, ORDER, literal, registry

FUNCTION = re.compile(r"^([A-Za-z][A-Za-z0-9]*):\s*\(([^)]*)\)\s*=>", re.M)


def generated_registry() -> str:
    return (
        "// Generated trusted registry data only; handwritten numerical functions remain separate.\nobaSourceRegistry: () => "
        + literal(registry())
        + "\n"
    )


def declarations() -> list[str]:
    result = []
    names = set()
    for name in ORDER:
        source = (NATIVE / (name + ".axon")).read_text()
        if name == "registry" and source != generated_registry():
            raise ValueError("Source registry metadata drift; regenerate the trusted binding")
        matches = list(FUNCTION.finditer(source))
        for index, match in enumerate(matches):
            function, parameters = match.group(1, 2)
            if function in names or not function.startswith("obaSource"):
                raise ValueError("Duplicate or non-Source declaration: " + function)
            names.add(function)
            body = source[
                match.end() : matches[index + 1].start()
                if index + 1 < len(matches)
                else len(source)
            ].strip()
            args = [p.strip() + ": Obj?" for p in parameters.split(",") if p.strip()]
            signature = ", ".join(args + ["returns: Obj?"])
            result.append(
                "  "
                + function
                + ": Func <\n    axon: "
                + json.dumps(body, ensure_ascii=False)
                + "\n    nodoc\n  > { "
                + signature
                + " }"
            )
    if len(result) != 102:
        raise ValueError("Expected complete102-function Source implementation")
    return result
