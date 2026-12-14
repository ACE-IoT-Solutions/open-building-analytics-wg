"""Metadata-only archive/body fingerprints; no numerical code generation."""

import hashlib
import json
import re
from pathlib import Path

from packages.axon.harness.run import RULES


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def metadata(package: Path):
    text = (package / "src/xeto/aceiot.oba/funcs.xeto").read_text()
    pattern = r'^  (\w+): Func <\n    axon: ("(?:[^"\\]|\\.)*")'
    bodies = {}
    for name, encoded in re.findall(pattern, text, re.M):
        if name in bodies:
            raise ValueError("Duplicate compiled function declaration")
        bodies[name] = hashlib.sha256(json.loads(encoded).encode()).hexdigest()
    if not bodies:
        raise ValueError("Missing compiled function declarations")
    return {
        "runtimeVersion": json.loads((package / "container/runtime.json").read_text())["version"],
        "librarySha256": digest(package / "lib/xeto/aceiot.oba.xetolib"),
        "rules": {rule: item[1] for rule, item in RULES.items()},
        "functionBodySha256": bodies,
    }
