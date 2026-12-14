"""Review-only material is checked without collecting or grading learner results."""

import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from scripts.glossary_data import project  # noqa: E402
from scripts.quiz_review import load_bank, render, validate_bank  # noqa: E402


def test_bank_has_two_questions_per_lesson_and_valid_evidence():
    bank = load_bank(ROOT)
    assert len(bank["questions"]) == 28
    assert not validate_bank(bank, ROOT)
    assert render(bank)["docs/quiz-review.md"] == (ROOT / "docs/quiz-review.md").read_text()


@pytest.mark.parametrize(
    "mutation", ["duplicate", "source", "lesson", "section", "key", "revision", "choices", "status"]
)
def test_invalid_question_is_rejected(mutation):
    bank = load_bank(ROOT)
    q = bank["questions"][0]
    if mutation == "duplicate":
        bank["questions"][1]["id"] = q["id"]
    elif mutation == "source":
        q["sources"][0]["id"] = "unknown-source"
    elif mutation == "lesson":
        q["lessonId"] = "missing-lesson"
    elif mutation == "section":
        q["sectionId"] = "time-events"
    elif mutation == "key":
        q["correctIndex"] = 4
    elif mutation == "revision":
        q["revision"] = 0
    elif mutation == "choices":
        q["choices"][1] = q["choices"][0]
    else:
        q["status"] = "verified"
    assert validate_bank(bank, ROOT)


def test_glossary_is_exact_spec_projection():
    actual = json.loads((ROOT / "web/src/data/glossary.generated.json").read_text())
    assert project(ROOT) == actual
    assert len(actual["entries"]) == 15
    assert all(entry["definition"] for entry in actual["entries"])
    assert actual["authority"]["sha256"]


@pytest.fixture
def fixture_root(tmp_path):
    for name in ["contracts", "spec"]:
        (tmp_path / name).symlink_to(ROOT / name, target_is_directory=True)
    directory = tmp_path / "web/src/data"
    directory.mkdir(parents=True)
    (directory / "lessons").symlink_to(ROOT / "web/src/data/lessons", target_is_directory=True)
    for name in [
        "quiz-bank.json",
        "quiz-questions-foundations.json",
        "quiz-questions-applications.json",
    ]:
        shutil.copyfile(ROOT / "web/src/data" / name, directory / name)
    return tmp_path


def cli(root, *args):
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts/quiz_review.py"), "--root", str(root), *args],
        capture_output=True,
        text=True,
    )


def test_actual_review_cli_fresh_missing_stale_and_invalid_evidence(fixture_root):
    root = fixture_root
    assert cli(root).returncode == 0
    assert cli(root, "--check").returncode == 0
    csv = root / "docs/quiz-review.csv"
    csv.write_text(csv.read_text() + "stale\n")
    assert cli(root, "--check").returncode != 0
    assert cli(root).returncode == 0
    (root / "docs/quiz-review.md").unlink()
    assert cli(root, "--check").returncode != 0
    assert cli(root).returncode == 0
    before = (root / "docs/quiz-review.md").read_bytes()
    p = root / "web/src/data/quiz-questions-foundations.json"
    module = json.loads(p.read_text())
    module[0]["correctIndex"] = 4
    p.write_text(json.dumps(module))
    assert cli(root).returncode != 0
    assert (root / "docs/quiz-review.md").read_bytes() == before


def test_question_module_path_cannot_escape_manifest_directory(fixture_root):
    p = fixture_root / "web/src/data/quiz-bank.json"
    manifest = json.loads(p.read_text())
    manifest["questionFiles"] = ["../../outside.json"]
    p.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="Invalid quiz bank manifest"):
        load_bank(fixture_root)


def test_unrelated_real_git_commit_preserves_authority_pin(tmp_path):
    (tmp_path / "spec").mkdir()
    shutil.copyfile(ROOT / "spec/README.md", tmp_path / "spec/README.md")
    pin = Path("web/src/data/glossary-provenance.json")
    (tmp_path / pin).parent.mkdir(parents=True)
    shutil.copyfile(ROOT / pin, tmp_path / pin)
    command = [
        "git",
        "-C",
        str(tmp_path),
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "-c",
        "core.hooksPath=/dev/null",
    ]
    subprocess.run([*command, "init", "-q"], check=True)
    subprocess.run([*command, "add", "."], check=True)
    subprocess.run([*command, "commit", "-qm", "authority"], check=True)
    before = project(tmp_path)
    (tmp_path / "unrelated.txt").write_text("unrelated content\n")
    subprocess.run([*command, "add", "."], check=True)
    subprocess.run([*command, "commit", "-qm", "unrelated"], check=True)
    assert project(tmp_path) == before
    shallow = tmp_path / "shallow"
    subprocess.run(
        ["git", "clone", "--quiet", "--depth=1", tmp_path.as_uri(), str(shallow)], check=True
    )
    assert (shallow / ".git/shallow").is_file()
    assert project(shallow) == before
    path = tmp_path / "spec/README.md"
    path.write_text(
        path.read_text().replace(
            "One precisely defined diagnostic algorithm", "A changed diagnostic definition"
        )
    )
    with pytest.raises(ValueError, match="Vocabulary source pin differs"):
        project(tmp_path)


@pytest.mark.parametrize("field", ["learnerResults", "receiverUrl", "scoringPolicy"])
def test_bank_schema_rejects_pending_result_policy_fields(field):
    bank = load_bank(ROOT)
    bank[field] = "not adopted"
    assert validate_bank(bank, ROOT)
