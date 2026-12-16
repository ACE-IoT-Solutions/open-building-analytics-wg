"""Runtime JSON inside upstream data is input evidence, including unknown additions."""

import json
from conformance.provenance import corpus_digest


def test_screening_runtime_data_and_inventory_change_sql_digest(tmp_path):
    package = tmp_path / "packages/sql/source_screening"
    data = package / "upstream/open_fdd/data"
    data.mkdir(parents=True)
    (package / "resources.json").write_text(
        json.dumps({"upstream/open_fdd/data/roles.json": "pinned"})
    )
    path = data / "roles.json"
    path.write_text('{"version":1}')
    before = corpus_digest(tmp_path, "sql")
    path.write_text('{"version":2}')
    changed = corpus_digest(tmp_path, "sql")
    assert changed != before
    extra = data / "unexpected.json"
    extra.write_text("{}")
    assert corpus_digest(tmp_path, "sql") != changed
