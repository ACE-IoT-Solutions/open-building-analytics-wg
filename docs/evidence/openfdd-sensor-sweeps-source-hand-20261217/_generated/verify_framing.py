"""Verify the pre-execution parameter framing repair without evaluating science."""
from pathlib import Path
import copy
import hashlib
import json

ROOT = Path(__file__).parent
first = json.loads((ROOT / 'hand28-first-source-draft.json').read_bytes())
current = json.loads((ROOT / 'hand28.json').read_bytes())
allowed = {
    'SV-RANGE': {'confirm_min': 0, 'require_run_proof': 1},
    'SV-FLATLINE': {'flatline_hours': 0.25, 'flatline_tol': 0.0625, 'require_run_proof': 1},
    'SV-SPIKE': {'confirm_min': 0, 'require_run_proof': 1},
    'SV-STALE': {'stale_after_hours': 0.5},
}
assert len(first['records']) == len(current['records']) == 28
for before, after in zip(first['records'], current['records']):
    assert before['id'] == after['id']
    restored = copy.deepcopy(after)
    policies = restored.pop('parametersByPolicy')
    constants = restored.pop('sourceConstants')
    assert policies == {
        'pandasExplicitOverrides': allowed[after['sourceRuleId']],
        'sqlAcceptedTuners': allowed[after['sourceRuleId']],
    }
    assert constants == {
        'normalHoldCapSeconds': 1800,
        'flatlineWindowSeconds': 900,
        'flatlineConfirmationSeconds': 300,
        'staleAfterSeconds': 1800,
        'otherValueSweepConfirmationSeconds': 0,
    }
    if after['sourceRuleId'] == 'SV-FLATLINE':
        assert restored.pop('explanation') == 'Both source policies confirm with300s here. Each true assessed hold is>=600s, so listed confirmed science is unchanged; no retired confirm_min override is sent.'
    restored['parameters'] = before['parameters']
    assert restored == before
first_outer, current_outer = copy.deepcopy(first), copy.deepcopy(current)
first_outer.pop('records')
current_outer.pop('records')
assert current_outer.pop('draftCorrection') == 'Preserved first unexecuted draft used common knobs including SQL-retired controls. Current per-policy tuners are exact accepted tuning_catalog keys; no source/API calls occurred in either epoch. All28 owned science expected literals remain unchanged.'
assert first_outer == current_outer
raw = (ROOT/'hand28.json').read_bytes()
assert json.loads((ROOT/'hand28-sha.json').read_bytes())['sha256'] == hashlib.sha256(raw).hexdigest()
print('28 exact expected objects/clock/value/proof records preserved; only parameter framing changed before calls')
