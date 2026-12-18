import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from packages.sql.tools.prepare_aircx_artifact import member
from scripts.aircx_r_custody import CONDITIONS

root = Path.cwd()
base = Path("docs/evidence/aircx-sql-production-source-20261218/_generated")
notes = "Native SQL completed-window AIRCx batch screening with explicit commissioned bindings, frozen IANA 2025b calendar data and full ten-field results; explicit PostgreSQL/DuckDB backends. Educational reference logic, not commissioned control."
rows = []
for name in CONDITIONS:
    p = "rules/aircx/" + name + "/card.yaml"
    before = (root / p).read_bytes()
    text = before.decode()
    a, b, _ = member(text, "implementations")
    c, d, old = member(text[a:b], "sql")
    c += a
    d += a
    assert old["status"] == "not_implemented" and old["path"] is None
    new = dict(
        old, status="implemented", path="packages/sql/aircx/rules/" + name + ".sql", notes=notes
    )
    token = json.dumps(new, ensure_ascii=True, separators=(",", ":"))
    after = (text[:c] + token + text[d:]).encode()
    expected = json.loads(before)
    expected["implementations"]["sql"] = new
    assert json.loads(after) == expected
    for phase, body in [("card-before", before), ("card-proposed", after)]:
        target = base / phase / p
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
    rows.append(
        dict(
            id="aircx." + name,
            path=p,
            before=hashlib.sha256(before).hexdigest(),
            proposed=hashlib.sha256(after).hexdigest(),
            beforeSpan=[c, d],
            afterSpan=[c, c + len(token)],
            queryPath=new["path"],
        )
    )
body = (json.dumps(dict(notes=notes, cards=rows), indent=2) + "\n").encode()
(base / "cards-proposal.json").write_bytes(body)
print(hashlib.sha256(body).hexdigest())
