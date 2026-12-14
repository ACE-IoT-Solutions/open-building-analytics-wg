"""Review artifacts report provenance without inventing approval or editing source content."""

import csv
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from scripts.check_learning_tone import audit, encode  # noqa: E402
from scripts.review_table import load, render, reviewer_kind  # noqa: E402


@pytest.fixture
def corpus(tmp_path):
    for relative in [
        "spec/sources.json",
        "rules/g36.mzvav/fc01/card.yaml",
        "docs/review/review-table.scss",
        "contracts/lesson.schema.json",
        "web/src/data/lessons/screening.json",
    ]:
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, path)
    return tmp_path


def card_path(root):
    return root / "rules/g36.mzvav/fc01/card.yaml"


def update_card(root, mutation):
    path = card_path(root)
    card = json.loads(path.read_text())
    mutation(card)
    path.write_text(json.dumps(card))


def cli(name, root, *arguments):
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / name), "--root", str(root), *arguments],
        capture_output=True,
        text=True,
    )


def test_report_preserves_names_scopes_register_status_and_csv_text(corpus):
    update_card(
        corpus, lambda card: card.update(title='<script>alert("x")</script>, original\ntext')
    )
    records, sources, source_sha = load(corpus)
    outputs = render(records, sources, source_sha, "body {color: black}")
    assert "<script>" not in outputs["rule-review.html"]
    assert "&lt;script&gt;" in outputs["rule-review.html"]
    rows = list(csv.DictReader(io.StringIO(outputs["rule-review.csv"])))
    assert rows[0]["title"] == records[0]["card"]["title"]
    status = json.loads(outputs["source-status.json"])
    assert status["cards"][0]["reviewers"][0]["name"] == records[0]["card"]["reviewers"][0]["name"]
    source = next(item for item in status["sources"] if item["id"] == "g36-2021-p")
    assert source["status"] == sources["g36-2021-p"]["status"]
    assert "retrieved" in source["status"]


@pytest.mark.parametrize(
    "mutation",
    [
        "missing-id",
        "duplicate",
        "reviewers-type",
        "anonymous",
        "invalid-date",
        "missing-reviewed-name",
        "unknown-source",
        "missing-locator",
        "bad-role",
    ],
)
def test_malformed_review_metadata_rejected(corpus, mutation):
    if mutation == "duplicate":
        destination = corpus / "rules/duplicate/copy/card.yaml"
        destination.parent.mkdir(parents=True)
        shutil.copyfile(card_path(corpus), destination)
    else:

        def mutate(card):
            if mutation == "missing-id":
                del card["id"]
            elif mutation == "reviewers-type":
                card["reviewers"] = "invented"
            elif mutation == "anonymous":
                card["reviewers"][0]["name"] = " "
            elif mutation == "invalid-date":
                card["reviewers"][0]["date"] = "2026-02-30"
            elif mutation == "missing-reviewed-name":
                card["reviewers"] = []
            elif mutation == "unknown-source":
                card["sources"][0]["id"] = "absent-source"
            elif mutation == "missing-locator":
                card["sources"][0]["locator"] = ""
            else:
                card["roles"]["required"][0] = None

        update_card(corpus, mutate)
    with pytest.raises(ValueError):
        load(corpus)


def test_draft_can_remain_unreviewed_but_explicit_acceptance_selector_fails(corpus):
    update_card(corpus, lambda card: card.update(status="draft", reviewers=[]))
    records, _, _ = load(corpus)
    assert records[0]["card"]["status"] == "draft"
    with pytest.raises(ValueError, match="named reviewer"):
        load(corpus, "g36.mzvav.*")
    with pytest.raises(ValueError, match="matches no card"):
        load(corpus, "unknown.*")


def test_identity_kind_is_never_inferred_human():
    assert reviewer_kind({"name": "Codex agent /root/spec"}) == "explicit agent record"
    assert reviewer_kind({"name": "Recorded Name"}) == "identity kind not asserted"


def test_review_cli_fresh_stale_missing_and_bad_input_do_not_change_card(corpus):
    path = card_path(corpus)
    original = path.read_bytes()
    assert cli("review_table.py", corpus).returncode == 0
    assert (
        cli(
            "review_table.py", corpus, "--check", "--require-named-reviewer", "g36.mzvav.*"
        ).returncode
        == 0
    )
    html = corpus / "docs/review/rule-review.html"
    html.write_text(html.read_text() + "stale")
    assert cli("review_table.py", corpus, "--check").returncode != 0
    assert cli("review_table.py", corpus).returncode == 0
    (corpus / "docs/review/source-status.json").unlink()
    assert cli("review_table.py", corpus, "--check").returncode != 0
    assert cli("review_table.py", corpus).returncode == 0
    assert path.read_bytes() == original
    before = html.read_bytes()
    update_card(corpus, lambda card: card.update(reviewers=[]))
    assert cli("review_table.py", corpus).returncode != 0
    assert html.read_bytes() == before


def test_descriptive_tone_does_not_promote_or_reject_negative_prose(corpus):
    path = corpus / "web/src/data/lessons/screening.json"
    data = json.loads(path.read_text())
    for section in data["sections"]:
        section["body"] = ["No diagnosis is established. It cannot prove a cause."]
    path.write_text(json.dumps(data))
    result = audit(corpus)
    assert result["totals"]["fractionWithNegation"] == 1
    assert result["documents"][0]["status"] == data["status"]
    assert "No ratio" in result["scope"]
    assert json.loads(encode(result)) == result


def test_tone_cli_detects_missing_stale_and_malformed_before_write(corpus):
    assert cli("check_learning_tone.py", corpus, "--check").returncode != 0
    assert cli("check_learning_tone.py", corpus).returncode == 0
    assert cli("check_learning_tone.py", corpus, "--check").returncode == 0
    path = corpus / "web/src/data/lessons/screening.json"
    lesson = json.loads(path.read_text())
    lesson["sections"][0]["body"][0] += " Inspect this evidence."
    path.write_text(json.dumps(lesson))
    assert cli("check_learning_tone.py", corpus, "--check").returncode != 0
    assert cli("check_learning_tone.py", corpus).returncode == 0
    output = corpus / "docs/review/learning-tone.json"
    before = output.read_bytes()
    lesson["sections"][0]["body"] = 1
    path.write_text(json.dumps(lesson))
    assert cli("check_learning_tone.py", corpus).returncode != 0
    assert output.read_bytes() == before


def test_source_status_change_makes_artifact_stale_without_promoting_card(corpus):
    assert cli("review_table.py", corpus).returncode == 0
    card_before = card_path(corpus).read_bytes()
    path = corpus / "spec/sources.json"
    register = json.loads(path.read_text())
    register["sources"][0]["status"] = "retrieved; scope still unreviewed"
    path.write_text(json.dumps(register))
    assert cli("review_table.py", corpus, "--check").returncode != 0
    assert cli("review_table.py", corpus).returncode == 0
    result = json.loads((corpus / "docs/review/source-status.json").read_text())
    assert (
        next(row for row in result["sources"] if row["id"] == register["sources"][0]["id"])[
            "status"
        ]
        == "retrieved; scope still unreviewed"
    )
    assert card_path(corpus).read_bytes() == card_before


def test_duplicate_register_identity_rejected(corpus):
    path = corpus / "spec/sources.json"
    data = json.loads(path.read_text())
    data["sources"].append(data["sources"][0])
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="Duplicate source"):
        load(corpus)
