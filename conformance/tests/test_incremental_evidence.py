"""Cache/admission mechanics, distinct from independent numerical conformance."""

import copy
import json
from pathlib import Path
import sys

import pytest

from conformance.build_matrix import build_matrix, load_reports
from conformance.evidence_inputs import rule_digest
from conformance.incremental import run_global
from conformance.tests import test_contract

corpus = test_contract.corpus
report = test_contract.report


def card(root, slug="first"):
    return root / "rules/oba" / slug / "card.yaml"


def edit(path, change):
    value = json.loads(path.read_bytes())
    change(value)
    path.write_text(json.dumps(value))


def scoped_report(root):
    value = report(root)
    value["ruleDigests"] = {
        "oba." + slug: rule_digest(root, card(root, slug), "python") for slug in ("first", "second")
    }
    path = root / "evidence.json"
    path.write_text(json.dumps(value))
    return path


def statuses(root, path):
    matrix = build_matrix(load_reports([path], root), root)
    return [row["languages"]["python"]["status"] for row in matrix["rules"]]


@pytest.mark.parametrize("mutation", ["definition", "vector", "implementation"])
def test_only_affected_rule_is_invalidated(corpus, mutation):
    own = corpus / "packages/python/src/open_building_analytics/rules/oba/own.py"
    if mutation == "implementation":
        own.parent.mkdir(parents=True)
        own.write_text("# independent leaf implementation\n")
        edit(
            card(corpus),
            lambda c: c["implementations"]["python"].update(path=str(own.relative_to(corpus))),
        )
    path = scoped_report(corpus)
    assert statuses(corpus, path) == ["verified", "verified"]
    if mutation == "definition":
        edit(card(corpus), lambda c: c.update(revision=c["revision"] + 1))
    elif mutation == "vector":
        case = card(corpus).parent / "vectors/fault/input.csv"
        case.write_text("changed input\n")
    else:
        own.write_text("# changed leaf implementation\n")
    assert statuses(corpus, path) == ["stale", "verified"]


def test_display_other_language_and_build_changes_do_not_expire_evidence(corpus):
    path = scoped_report(corpus)
    before = path.read_bytes()
    edit(card(corpus), lambda c: c.update(title="New teaching title", status="reviewed"))
    edit(card(corpus), lambda c: c["implementations"]["cdl"].update(reason="not applicable"))
    (corpus / "web").mkdir()
    (corpus / "web/build.txt").write_text("another build")
    (corpus / "conformance/incremental.py").write_text("# cache orchestration edit")
    (corpus / "conformance/evidence_artifacts.py").write_text("# artifact storage edit")
    (corpus / "spec/unrelated-profile.json").write_text("{}")
    assert statuses(corpus, path) == ["verified", "verified"]
    assert path.read_bytes() == before


@pytest.mark.parametrize("dependency", ["spec/semantics.md", "packages/python/rules.py"])
def test_shared_semantics_and_runtime_changes_invalidate_dependents(corpus, dependency):
    path = scoped_report(corpus)
    (corpus / dependency).write_text("new shared evaluation contract")
    assert statuses(corpus, path) == ["stale", "stale"]


def test_missing_fingerprints_cannot_fall_back_to_legacy_hash(corpus):
    path = scoped_report(corpus)
    edit(path, lambda r: r["ruleDigests"].pop("oba.first"))
    with pytest.raises(ValueError, match="digest membership differs"):
        load_reports([path], corpus)


def test_nested_card_roles_bind_relevant_registry_definitions(corpus):
    roles = json.loads(card(corpus).read_bytes())["roles"]
    names = [r["name"] for group in roles.values() for r in group]
    registry = corpus / "spec/roles/oba-roles.json"
    registry.parent.mkdir()
    registry.write_text(
        json.dumps(
            {
                "roles": [
                    *[dict(name=name, unit="1") for name in names],
                    dict(name="unrelated-role", unit="1"),
                ]
            }
        )
    )
    path = scoped_report(corpus)
    edit(registry, lambda r: r["roles"][-1].update(unit="unrelated edit"))
    assert statuses(corpus, path) == ["verified", "verified"]
    edit(registry, lambda r: r["roles"][0].update(unit="changed scientific definition"))
    assert statuses(corpus, path) == ["stale", "stale"]


@pytest.mark.parametrize("language", ["python", "rust", "sql", "r", "axon", "cdl"])
def test_definition_and_capability_scoping_for_every_adapter(corpus, language):
    before = rule_digest(corpus, card(corpus), language)
    edit(card(corpus, "second"), lambda c: c.update(revision=c["revision"] + 1))
    other = "rust" if language == "python" else "python"
    edit(
        card(corpus),
        lambda c: c["implementations"][other].update(
            path="packages/other/new-native-kernel.py", status="implemented", expressible=True
        ),
    )
    assert rule_digest(corpus, card(corpus), language) == before
    edit(card(corpus), lambda c: c.update(revision=c["revision"] + 1))
    assert rule_digest(corpus, card(corpus), language) != before


@pytest.fixture
def driver(corpus):
    """A subprocess protocol fixture; its rows establish no numerical qualification."""
    path = corpus / "fixture_driver.py"
    value = report(corpus)
    path.write_text(
        "import json, pathlib, sys\n"
        f"value = json.loads({json.dumps(value)!r})\n"
        "rule, out = sys.argv[1:]\n"
        "value['results'] = [r for r in value['results'] if rule == '*' or r['ruleId'] == rule]\n"
        "log = pathlib.Path('executions.jsonl')\n"
        "with log.open('a') as handle: handle.write(json.dumps(rule) + '\\n')\n"
        "if pathlib.Path('fail').exists(): value['results'][0].update({'pass':False,'differences':['fixture failure']})\n"
        "pathlib.Path(out).write_text(json.dumps(value))\n"
    )
    return [sys.executable, str(path), "{rule}", "{out}"]


def run(root, driver, **kwargs):
    return run_global(
        root, "python", root / "result.json", driver, runtime="test-runtime", **kwargs
    )


def executions(root):
    return [json.loads(line) for line in (root / "executions.jsonl").read_text().splitlines()]


def test_single_rule_can_retain_native_receipts(corpus, driver):
    work = corpus / "retained"
    assert run(corpus, driver, pattern="oba.first", work_dir=work) == 0
    captured = (work / "results.json").read_bytes()
    assert run(corpus, driver, pattern="oba.first", work_dir=work) == 0
    assert (work / "results.json").read_bytes() == captured
    assert executions(corpus) == ["oba.first"]


def test_multiple_pending_rules_cannot_share_one_retained_directory(corpus, driver):
    with pytest.raises(ValueError, match="one pending rule or a batch"):
        run(corpus, driver, work_dir=corpus / "retained")
    assert not (corpus / "executions.jsonl").exists()


def test_failed_native_producer_keeps_its_owned_diagnostics(corpus):
    script = corpus / "failed.py"
    script.write_text(
        "import pathlib,sys\n"
        "pathlib.Path(sys.argv[2]).parent.joinpath('native.stderr').write_text('fixture failure')\n"
        "sys.exit(2)\n"
    )
    work = corpus / "retained"
    with pytest.raises(ValueError, match="produced no report"):
        run(
            corpus,
            [sys.executable, str(script), "{rule}", "{out}"],
            pattern="oba.first",
            work_dir=work,
        )
    assert (work / "native.stderr").read_text() == "fixture failure"
    assert not (corpus / "result.json").exists()


def test_rerun_only_changed_checks_and_preserve_evidence_bytes(corpus, driver):
    assert run(corpus, driver) == 0
    assert executions(corpus) == ["oba.first", "oba.second"]
    before = (corpus / "result.json").read_bytes()
    assert run(corpus, driver) == 0
    assert (corpus / "result.json").read_bytes() == before
    assert len(executions(corpus)) == 2
    edit(card(corpus), lambda c: c.update(revision=c["revision"] + 1))
    assert run(corpus, driver) == 0
    assert executions(corpus) == ["oba.first", "oba.second", "oba.first"]
    assert statuses(corpus, corpus / "result.json") == ["verified", "verified"]


@pytest.mark.parametrize(
    "mutation", ["failed", "partial", "duplicate", "runtime", "force", "legacy"]
)
def test_unusable_cache_is_executed_again(corpus, driver, mutation):
    assert run(corpus, driver) == 0
    path = corpus / "result.json"
    kwargs = {}
    if mutation == "failed":
        edit(path, lambda r: r["results"][0].update({"pass": False, "differences": ["failed"]}))
    elif mutation == "partial":
        edit(path, lambda r: r["results"].pop(0))
    elif mutation == "duplicate":
        edit(path, lambda r: r["results"].append(copy.deepcopy(r["results"][0])))
    elif mutation == "runtime":
        edit(path, lambda r: r.update(cacheContext="0" * 64))
    elif mutation == "force":
        kwargs["force"] = True
    else:
        edit(path, lambda r: r.pop("ruleDigests"))
    assert run(corpus, driver, **kwargs) == 0
    assert len(executions(corpus)) > 2


def test_failed_execution_is_published_as_failure_and_never_reused(corpus, driver):
    (corpus / "fail").touch()
    assert run(corpus, driver) == 1
    assert statuses(corpus, corpus / "result.json") == ["failing", "failing"]
    assert run(corpus, driver) == 1
    assert len(executions(corpus)) == 4


def test_batch_campaign_reuses_only_complete_native_evidence(corpus, driver):
    assert run(corpus, driver, batch=True) == 0
    assert executions(corpus) == ["*"]
    assert run(corpus, driver, batch=True) == 0
    assert executions(corpus) == ["*"]
    edit(card(corpus), lambda c: c.update(revision=c["revision"] + 1))
    assert run(corpus, driver, batch=True) == 0
    assert executions(corpus) == ["*", "*"]


def test_input_mutation_during_execution_never_publishes(corpus, driver):
    script = Path(driver[1])
    script.write_text(
        script.read_text()
        + "\npathlib.Path('spec/semantics.md').write_text('changed during run')\n"
    )
    with pytest.raises(ValueError, match="changed during execution"):
        run(corpus, driver)
    assert not (corpus / "result.json").exists()


def test_nonzero_native_exit_cannot_become_a_passing_cache_hit(corpus, driver):
    script = Path(driver[1])
    script.write_text(script.read_text() + "\nsys.exit(1)\n")
    with pytest.raises(ValueError, match="failed despite passing rows"):
        run(corpus, driver)
    assert not (corpus / "result.json").exists()


def test_cached_artifacts_are_restored_for_later_parity_checks(corpus, driver):
    script = Path(driver[1])
    script.write_text(
        script.read_text()
        + (
            "\nartifact = pathlib.Path('packages/python/build/graph.json')\n"
            "artifact.parent.mkdir(parents=True, exist_ok=True)\n"
            "artifact.write_text('native fixture artifact')\n"
        )
    )
    artifacts = ["packages/python/build/graph.json"]
    assert run(corpus, driver, batch=True, artifacts=artifacts) == 0
    artifact = corpus / artifacts[0]
    artifact.write_text("overwritten by an unrelated precheck")
    assert run(corpus, driver, batch=True, artifacts=artifacts) == 0
    assert artifact.read_text() == "native fixture artifact"
    assert executions(corpus) == ["*"]
    artifact.unlink()
    value = json.loads((corpus / "result.json").read_bytes())
    digest = next(iter(value["artifactDigests"].values()))
    (corpus / ".conformance-artifacts/python" / digest).write_text("corrupt cache object")
    assert run(corpus, driver, batch=True, artifacts=artifacts) == 0
    assert executions(corpus) == ["*", "*"]


def test_artifact_cache_cannot_replace_source_files(corpus, driver):
    with pytest.raises(ValueError, match="build directory"):
        run(corpus, driver, batch=True, artifacts=["packages/python/rules.py"])
    assert not (corpus / "executions.jsonl").exists()


def test_changed_scope_does_not_execute_or_restamp_an_unrelated_stale_receipt(corpus, driver):
    assert run(corpus, driver) == 0
    original = json.loads((corpus / "result.json").read_bytes())
    for slug in ("first", "second"):
        edit(card(corpus, slug), lambda c: c.update(revision=c["revision"] + 1))
    assert run(corpus, driver, affected={"oba.first"}) == 0
    updated = json.loads((corpus / "result.json").read_bytes())
    assert executions(corpus) == ["oba.first", "oba.second", "oba.first"]
    assert updated["ruleDigests"]["oba.second"] == original["ruleDigests"]["oba.second"]
    assert [r for r in updated["results"] if r["ruleId"] == "oba.second"] == [
        r for r in original["results"] if r["ruleId"] == "oba.second"
    ]
    assert statuses(corpus, corpus / "result.json") == ["verified", "stale"]


def test_no_changed_rules_preserves_receipt_bytes_without_native_execution(corpus, driver):
    assert run(corpus, driver) == 0
    before = (corpus / "result.json").read_bytes()
    edit(card(corpus), lambda c: c.update(revision=c["revision"] + 1))
    assert run(corpus, driver, affected=set()) == 0
    assert (corpus / "result.json").read_bytes() == before
    assert executions(corpus) == ["oba.first", "oba.second"]


def test_partial_refresh_cannot_relabel_unrelated_rows_with_a_new_runtime(corpus, driver):
    assert run(corpus, driver) == 0
    old = json.loads((corpus / "result.json").read_bytes())
    old["cacheContext"] = "f" * 64
    (corpus / "result.json").write_text(json.dumps(old))
    assert run(corpus, driver, affected={"oba.first"}) == 0
    refreshed = json.loads((corpus / "result.json").read_bytes())
    assert "cacheContext" not in refreshed
    assert refreshed["ruleDigests"]["oba.second"] == old["ruleDigests"]["oba.second"]
    assert executions(corpus) == ["oba.first", "oba.second", "oba.first"]


@pytest.mark.parametrize("affected", ["oba.first", [None], {"oba.unknown"}])
def test_invalid_change_selection_cannot_silently_skip_verification(corpus, driver, affected):
    with pytest.raises(ValueError, match="Affected rules|Unknown affected"):
        run(corpus, driver, affected=affected)
    assert not (corpus / "executions.jsonl").exists()


@pytest.mark.parametrize("force", ["0", "1"])
def test_ci_scope_requires_an_explicit_flag_not_inherited_test_environment(
    tmp_path, monkeypatch, force
):
    from conformance import incremental

    scope = tmp_path / "plan.json"
    scope.write_text(json.dumps({"rules": {"python": ["oba.first"]}}))
    monkeypatch.setenv("OBA_CI_CHANGE_PLAN", str(scope))
    monkeypatch.setenv("OBA_CONFORMANCE_FORCE", force)
    observed = []

    def observe(*args, **kwargs):
        observed.append(kwargs["affected"])
        return 0

    monkeypatch.setattr(incremental, "run_global", observe)
    arguments = ["incremental", "--language", "python", "--out", str(tmp_path / "result.json")]
    command = ["--", "python", "fixture.py", "--rules", "{rule}", "--out", "{out}"]
    monkeypatch.setattr(sys, "argv", arguments + command)
    assert incremental.main() == 0
    assert observed == [None]
    monkeypatch.setattr(sys, "argv", arguments + ["--change-plan", str(scope)] + command)
    assert incremental.main() == 0
    assert observed == [None, None if force == "1" else ["oba.first"]]
