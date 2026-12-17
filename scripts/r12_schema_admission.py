"""Exact whole-schema R12 capability custody; no scientific implementation imports."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

EVIDENCE = Path("docs/evidence/r12-schema-admission-proposal-20261217/_generated")
BEFORE_RAW = "ff610b3ab599ede9885a6c06016664f7b89ee191e30554d4fc7ccc85b66ef1fc"
AFTER_CANONICAL = "034a650ea32d868d38a9a79c31d38b2f71a1ad58c665ad7a08c1b6b2821c9c23"
R12_PATHS = {
    **{f"openfdd.econ-{n}": f"packages/r/R/econ-{n}.R" for n in range(1, 7)},
    **{
        f"openfdd.{name}": f"packages/r/R/{name}.R"
        for name in (
            "sched-1",
            "sched-247",
            "sched-motor-offhrs",
            "short-cycle",
            "reset-1",
            "trim-1",
        )
    },
}


def canonical(document):
    body = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(body.encode()).hexdigest()


def before_r12_schema(document, root=None):
    """Peel only the exact reviewed complete schema; unknown changes stay visible."""
    result = deepcopy(document)
    if canonical(result) != AFTER_CANONICAL:
        return result
    repository = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    body = (repository / EVIDENCE / "rule-card-before.json").read_bytes()
    if hashlib.sha256(body).hexdigest() != BEFORE_RAW:
        raise ValueError("R12 schema beforeimage witness differs")
    return json.loads(body)
