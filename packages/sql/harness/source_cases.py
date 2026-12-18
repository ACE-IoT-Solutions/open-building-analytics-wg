"""Original request/expected authority decoding only; no evaluator imports or rule math."""

import json
from pathlib import Path

from conformance import economizer, reset_trim, schedule_runtime
from scripts import economizer_custody, reset_trim_metadata

from packages.sql.harness.source_native import FIXED, SCHEDULE

COUNTS = {
    "openfdd.sched-1": 109,
    "openfdd.sched-247": 118,
    "openfdd.sched-motor-offhrs": 147,
    "openfdd.short-cycle": 151,
    "openfdd.reset-1": 43,
    "openfdd.trim-1": 27,
    **{"openfdd.econ-" + str(i): n for i, n in enumerate((49, 47, 75, 64, 58, 62), 1)},
}


def composite_member(raw, wanted):
    """Preserve literal request numbers and decoded string-token spellings."""
    text = raw.decode("utf-8")
    decoder = json.JSONDecoder(parse_int=str, parse_float=str)
    index = 1
    while True:
        while text[index] in " \r\n\t":
            index += 1
        name, index = decoder.raw_decode(text, index)
        while text[index] in " \r\n\t":
            index += 1
        if text[index] != ":":
            raise ValueError("Invalid composite member separator")
        index += 1
        while text[index] in " \r\n\t":
            index += 1
        start = index
        _, index = decoder.raw_decode(text, index)
        if name == wanted:
            return text[start:index].encode("utf-8")
        while text[index] in " \r\n\t":
            index += 1
        if text[index] != ",":
            raise ValueError("Missing composite literal member")
        index += 1


def validate_authorities(root):
    errors = reset_trim_metadata.validate_custody(Path(root)) + economizer_custody.audit(Path(root))
    schedule_runtime.authority_paths(Path(root))
    if errors:
        raise ValueError("Original source authorities differ: " + repr(errors))


def cases(root, card):
    selected = card["id"]
    if selected not in SCHEDULE | FIXED:
        raise ValueError("Unknown source SQL family identity")
    base = Path(root) / "rules/openfdd" / selected.removeprefix("openfdd.") / "vectors"
    result = []
    if selected in SCHEDULE:
        for path in sorted(base.glob("*/request.json")):
            record = schedule_runtime.decode_case(path, selected, root=root)
            literal = record["request"].encode("utf-8")
            if literal != path.read_bytes():
                raise ValueError("Schedule original request bytes differ")
            result.append(
                {
                    "id": record["id"],
                    "request": literal,
                    "expected": record["expected"],
                    "path": path,
                }
            )
    elif selected in ("openfdd.reset-1", "openfdd.trim-1"):
        for path in sorted(base.glob("*/case.json")):
            record = reset_trim.decode_case(path, selected, root=root)
            literal = composite_member(path.read_bytes(), "request")
            if literal.decode("utf-8") != reset_trim.request_json(path, selected, root=root):
                raise ValueError("RESET/TRIM original request extraction differs")
            result.append(
                {
                    "id": record["case_id"],
                    "request": literal,
                    "expected": record["expected"],
                    "path": path,
                }
            )
    else:
        for path in sorted(base.glob("*/case.json")):
            record = json.loads(path.read_bytes())
            if record.get("ruleId") != selected or record.get("profileId") != economizer.PROFILE:
                raise ValueError("ECON original case identity differs")
            literal = path.with_name("request.json").read_bytes()
            request = json.loads(literal)
            if request.get("ruleId") != selected:
                raise ValueError("ECON literal request identity differs")
            result.append(
                {
                    "id": record["id"],
                    "request": literal,
                    "expected": json.loads(path.with_name("expected.json").read_bytes()),
                    "path": path,
                }
            )
    if len(result) != COUNTS[selected] or len({row["id"] for row in result}) != len(result):
        raise ValueError("Original source SQL per-rule membership differs")
    return result


def compare(actual, expected, selected):
    if selected in SCHEDULE:
        return schedule_runtime.compare(actual, expected)
    if selected in ("openfdd.reset-1", "openfdd.trim-1"):
        return reset_trim.compare(actual, expected)
    return economizer.compare(actual, expected)
