"""Private APAR metadata/declarations only; never generate or interpret scientific code."""

import hashlib
import json
from pathlib import Path
import re

from packages.axon.harness.source_transport import literal
from packages.axon.harness.apar_policy import NOTES

PACKAGE = Path(__file__).resolve().parents[1]
NATIVE = PACKAGE / "native/apar"
AUTHORITY_SHA = "d6a5cf7bb269ee232620b02c4941bb14696b55aa4747d7c6b6c7ccd5c859eee2"
FUNCTION = re.compile(r"^([A-Za-z][A-Za-z0-9]*):\s*\(([^)]*)\)\s*=>", re.M)
ORDER = (
    "value",
    "arithmetic",
    "context",
    "binding",
    "clock",
    "frame",
    "predicates_a",
    "predicates_b",
    "banks",
    "transitions",
    "summary",
    "diagnostics",
    "engine",
    "api",
)


def authority() -> dict:
    body = (NATIVE / "authority.json").read_bytes()
    if hashlib.sha256(body).hexdigest() != AUTHORITY_SHA:
        raise ValueError("Immutable APAR authority metadata differs")
    return json.loads(body)


def strict_card(path: Path) -> dict:
    def unique(pairs):
        result = {}
        for name, value in pairs:
            if name in result:
                raise ValueError("Duplicate decoded card key: " + name)
            result[name] = value
        return result

    value = json.loads(path.read_text(), object_pairs_hook=unique)
    if not isinstance(value, dict):
        raise ValueError("Physical card must be an object")
    return value


def metadata_source(repository: Path) -> str:
    frozen = authority()
    lines = ["// Generated metadata only; handwritten APAR bodies are copied unchanged."]
    lines.append("obaAparIds: () => " + literal(list(frozen["cards"])))
    lines.append("obaAparAdmissionNotes: () => " + literal(NOTES))
    for index in range(1, 29):
        identity = f"apar.r{index:02}"
        card = strict_card(repository / f"rules/apar/r{index:02}/card.yaml")
        record = next(row for row in frozen["registry"]["rules"] if row["cardId"] == identity)
        lines.append(f"obaAparBaseline{index:02}: () => " + literal(frozen["cards"][identity]))
        lines.append(f"obaAparDeclared{index:02}: () => " + literal(card))
        lines.append(f"obaAparRecord{index:02}: () => " + literal(record))
    for name in ("Baseline", "Declared", "Record"):
        lines.append(f"obaApar{name}: (identity) => do")
        for index in range(1, 29):
            lines.append(f'  if (identity == "apar.r{index:02}") return obaApar{name}{index:02}()')
        lines += ['  obaAparFail("not_implemented","/ruleId","Unknown exact APAR selector")', "end"]
    return "\n".join(lines) + "\n"


def declarations(repository: Path) -> list[str]:
    sources = [metadata_source(repository)] + [
        (NATIVE / (name + ".axon")).read_text() for name in ORDER
    ]
    result, seen = [], set()
    for source in sources:
        matches = list(FUNCTION.finditer(source))
        for index, match in enumerate(matches):
            name, parameters = match.group(1, 2)
            if name in seen or not name.startswith("obaApar"):
                raise ValueError("Duplicate/non-APAR function: " + name)
            seen.add(name)
            body = source[
                match.end() : matches[index + 1].start()
                if index + 1 < len(matches)
                else len(source)
            ].strip()
            arguments = [name.strip() + ": Obj?" for name in parameters.split(",") if name.strip()]
            signature = ", ".join(arguments + ["returns: Obj?"])
            result.append(
                "  "
                + name
                + ": Func <\n    axon: "
                + json.dumps(body, ensure_ascii=False)
                + "\n    nodoc\n  > { "
                + signature
                + " }"
            )
    return result


def write_card_witness(repository: Path) -> None:
    """Bind actual compiled APAR declaration bytes and selected physical card files."""
    import zipfile

    source = PACKAGE / "src/xeto/aceiot.oba/funcs.xeto"
    expected = "\n\n".join(declarations(repository))
    if expected not in source.read_text():
        raise ValueError("Compiled input lacks exact current APAR declarations")
    artifact = PACKAGE / "lib/xeto/aceiot.oba.xetolib"
    with zipfile.ZipFile(artifact) as archive:
        if archive.read("funcs.xeto") != source.read_bytes():
            raise ValueError("Actual APAR library source differs")
    record = {
        "schemaVersion": "oba-apar-axon-card-witness-v1",
        "authoritySha256": AUTHORITY_SHA,
        "librarySha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
        "cards": {
            f"rules/apar/r{number:02}/card.yaml": hashlib.sha256(
                (repository / f"rules/apar/r{number:02}/card.yaml").read_bytes()
            ).hexdigest()
            for number in range(1, 29)
        },
    }
    target = PACKAGE / "build/apar-card-witness.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(record, indent=2) + "\n")
