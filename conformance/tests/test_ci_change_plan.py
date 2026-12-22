"""A real Git diff must select changed scientific dependencies, not portal edits."""

import json
import subprocess

import pytest

from conformance.tests import test_contract
from scripts.ci.change_plan import LANGUAGES, base_ref, plan

corpus = test_contract.corpus


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


@pytest.fixture
def repository(corpus):
    for slug in ("first", "second"):
        path = corpus / f"rules/oba/{slug}/card.yaml"
        card = json.loads(path.read_bytes())
        implementation = f"packages/python/src/open_building_analytics/rules/oba/{slug}.py"
        card["implementations"]["python"]["path"] = implementation
        path.write_text(json.dumps(card))
        source = corpus / implementation
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text("# independent leaf\n")
    git(corpus, "init", "--initial-branch=main")
    git(corpus, "config", "user.name", "CI fixture")
    git(corpus, "config", "user.email", "fixture@example.invalid")
    git(corpus, "add", ".")
    git(corpus, "commit", "-m", "baseline")
    return corpus, git(corpus, "rev-parse", "HEAD")


def commit(root, relative, text):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    git(root, "add", ".")
    git(root, "commit", "-m", "fixture change")


def test_ui_edit_never_selects_rule_validation_or_native_campaigns(repository):
    root, base = repository
    commit(root, "web/src/styles/layout.scss", "body { color: blue; }\n")
    result = plan(root, base)
    assert result["jobs"]["web"]
    assert not any(result["jobs"][name] for name in (*LANGUAGES, "cards", "native", "tooling"))
    assert result["validationRules"] == []
    assert all(ids == [] for ids in result["rules"].values())


def test_one_leaf_change_selects_only_its_rule_and_language(repository):
    root, base = repository
    commit(
        root, "packages/python/src/open_building_analytics/rules/oba/first.py", "# changed leaf\n"
    )
    result = plan(root, base)
    assert result["rules"]["python"] == ["oba.first"]
    assert all(result["rules"][language] == [] for language in LANGUAGES if language != "python")


def test_shared_runtime_change_selects_both_dependents(repository):
    root, base = repository
    commit(root, "packages/python/src/open_building_analytics/core/shared.py", "# shared runtime\n")
    assert plan(root, base)["rules"]["python"] == ["oba.first", "oba.second"]


def test_vector_change_selects_only_its_card(repository):
    root, base = repository
    commit(root, "rules/oba/first/vectors/fault/input.csv", "changed scientific input\n")
    result = plan(root, base)
    assert result["rules"]["python"] == ["oba.first"]
    assert result["validationRules"] == ["oba.first"]


def test_display_only_card_edit_validates_card_without_replaying_evaluator(repository):
    root, base = repository
    relative = "rules/oba/first/card.yaml"
    card = json.loads((root / relative).read_bytes())
    card["title"] = "Better teaching title"
    commit(root, relative, json.dumps(card))
    result = plan(root, base)
    assert not result["jobs"]["native"]
    assert result["validationRules"] == ["oba.first"]


def test_deleted_shared_source_invalidates_dependents(repository):
    root, _ = repository
    commit(root, "packages/python/src/open_building_analytics/core/shared.py", "# shared\n")
    base = git(root, "rev-parse", "HEAD")
    git(root, "rm", "packages/python/src/open_building_analytics/core/shared.py")
    git(root, "commit", "-m", "remove shared member")
    assert plan(root, base)["rules"]["python"] == ["oba.first", "oba.second"]


def test_explicit_full_audit_runs_even_on_a_ui_only_commit(repository):
    root, base = repository
    commit(root, "web/layout.scss", "# UI only\n")
    result = plan(root, base, full=True)
    assert all(result["jobs"].values())
    assert result["rules"]["python"] == ["oba.first", "oba.second"]


def test_push_and_pr_bases_do_not_depend_on_event_forcing_all_jobs(repository):
    root, base = repository
    commit(root, "web/layout.scss", "# UI only\n")
    assert base_ref(root, {"before": base}) == base
    assert base_ref(root, {"pull_request": {"base": {"sha": base}}}) == base
    assert base_ref(root, {}) == base
