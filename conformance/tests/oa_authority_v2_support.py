"""Exact reviewed OA build-hook inverse for historical CHW source assertions only."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / "docs/evidence/oa1-authority-v2-20261217/_generated/build-hook-custody.json"
LEDGER_SHA = "9db2533cd26941ba5596d1f1ae80c4a5c0be96bc9f6c12c4193b2e23e9bfcc18"


def before_oa_build_hook(name, body):
    raw = LEDGER.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == LEDGER_SHA
    record = json.loads(raw).get(name)
    if record is None or hashlib.sha256(body).hexdigest() != record["afterSha256"]:
        return body
    before = (ROOT / record["preimagePath"]).read_bytes()
    assert hashlib.sha256(before).hexdigest() == record["beforeSha256"]
    return before
