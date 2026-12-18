"""Independent arithmetic review of saved literal hands; no evaluator imports."""

from pathlib import Path
from fractions import Fraction
import hashlib
import json

BASE = Path('/tmp/oba-zone-three-full-pipeline-source-20261218')
OLD = BASE / 'freeze1/WHOLE-HAND8.json'
NEW = BASE / 'hand-seven-kind-addition1/WHOLE-HAND17-ADDITIVE.json'
old = json.loads(OLD.read_bytes())
new = json.loads(NEW.read_bytes())
cases = old['cases'] + new['cases']
sidecars = {c['id']: c for c in new['sidecars25']}
assert len(cases) == len(sidecars) == 25
fields = set(cases[0]['expected19'])
assert len(fields) == 19
defaults = {
    'ZONE-CO2-HI': dict(co2_high_ppm=1000, require_occupied=1.0, confirm_min=5.0),
    'ZONE-RH': dict(rh_lo=30, rh_hi=60, require_occupied=1.0, confirm_min=5.0),
    'ZONE-TEMP-SP': dict(temp_tol=2.777778, require_occupied=1.0, confirm_min=5.0),
}
series = early = 0
for case in cases:
    identity, inputs, expected = case['rule'], case['input'], case['expected19']
    assert set(expected) == fields
    assert expected['rule_id'] == identity and expected['equipment_id'] == 'ZONE-1'
    assert expected['site_id'] == expected['building_id'] == ''
    assert expected['equipment_type'] == 'VAV' and expected['debug'] is None
    params = {
        **defaults[identity], 'require_operational_gate': 1.0,
        'startup_delay_min': 0.0, 'minimum_active_coverage_pct': 5.0,
        **inputs['parameters'],
    }
    fingerprint = hashlib.sha1(json.dumps(
        {'rule_id': identity, 'params': params, 'gates': True}, sort_keys=True,
    ).encode()).hexdigest()[:12]
    assert expected['params_fingerprint'] == (
        '' if inputs['equipmentKind'] == 'chiller' else fingerprint
    )
    clock = inputs['indexSeconds']
    idx = sidecars[case['id']]['inputIndex']
    assert idx['ticks'] == [str(t * 1000000) for t in clock]
    assert idx['labels'] == case['expectedIndexLabels']
    assert idx['unit'] == 'us' and idx['timezone'] == 'UTC' and idx['name'] is None
    if expected['raw_fault'] is None:
        early += 1
        assert expected['confirmed_fault'] is None and expected['plot_series'] == {}
        assert expected['applicable'] is False
        assert expected['sample_count'] == expected['fault_sample_count'] == 0
        assert sidecars[case['id']]['raw'] is sidecars[case['id']]['confirmed'] is None
        continue
    series += 1
    rows = inputs['rows']
    if identity == 'ZONE-CO2-HI':
        raw = [r['zone_air_co2'] > 1000 for r in rows]
        plots = {'zone_air_co2': [r['zone_air_co2'] for r in rows]}
    elif identity == 'ZONE-RH':
        raw = [r.get('zone_air_relative_humidity', 45) < 30 or
               r.get('zone_air_relative_humidity', 45) > 60 for r in rows]
        plots = {}
    else:
        raw = [abs(r['zone_air_temperature'] - r['zone_air_temperature_setpoint']) >
               params['temp_tol'] for r in rows]
        plots = {'zone_air_temperature': [r['zone_air_temperature'] for r in rows]}
    deltas = [b - a for a, b in zip(clock, clock[1:])] + [0]
    holds = [d if 0 < d <= 3600 else 0 for d in deltas]
    confirmation, cumulative = [], 0
    for n, value in enumerate(raw):
        if n == 0 or value != raw[n-1] or deltas[n-1] > 3600:
            cumulative = 0
        cumulative += holds[n] if value else 0
        confirmation.append(value and (
            params['confirm_min'] <= 0 or cumulative >= params['confirm_min'] * 60
        ))
    fault_seconds = sum(h for h, flag in zip(holds, confirmation) if flag)
    all_seconds = sum(holds)
    hours = Fraction(fault_seconds, 3600)
    pct = Fraction(100 * fault_seconds, all_seconds) if all_seconds else Fraction(0)
    assert expected['raw_fault'] == raw, case['id']
    assert expected['confirmed_fault'] == confirmation, case['id']
    assert expected['plot_series'] == plots
    assert expected['fault_sample_count'] == sum(confirmation)
    assert expected['sample_count'] == len(rows) and expected['applicable'] is True
    assert expected['fault_hours'] == round(float(hours), 2)
    assert expected['fault_pct'] == round(float(pct), 2)
    assert expected['status'] == ('FAULT' if any(confirmation) else 'PASS')
    assert expected['notes'] == (
        f'{float(hours):.1f}h fault ({float(pct):.1f}% of active)'
        if any(confirmation) else 'No confirmed faults'
    )
    for name in ('raw', 'confirmed'):
        assert sidecars[case['id']][name] == dict(index=idx, dtype='bool', name=None)
    assert sidecars[case['id']]['plots'] == {
        role: dict(index=idx, dtype='int64', name=role) for role in plots
    }
    quality = expected['metrics']['quality']
    assert quality['valid_sample_count'] == len(quality['roles']) * len(rows)
    assert quality['invalid_sample_count'] == 0 and quality['valid_coverage'] == 1.0
    assert quality['reason_counts'] == {} and quality['quality_confidence'] == 1.0
    for role, record in quality['roles'].items():
        assert record['role'] == role and record['valid_sample_count'] == len(rows)
        assert record['invalid_sample_count'] == 0 and record['valid_coverage'] == 1.0
        assert record['reason_counts'] == {} and record['quality_confidence'] == 1.0
        assert record['first_valid_timestamp'] == case['expectedIndexLabels'][0]
        assert record['last_valid_timestamp'] == case['expectedIndexLabels'][-1]

receipt = dict(
    result='PASS', cases=25, seriesCases=series, earlyReturnCases=early,
    oldSHA256=hashlib.sha256(OLD.read_bytes()).hexdigest(),
    additiveSHA256=hashlib.sha256(NEW.read_bytes()).hexdigest(),
    scope='Literal hand masks, exact integer holds/rational durations, counts, fingerprints, '
          'ordinary all-valid quality records and typed sidecars; no candidate or Source calls. '
          'Early return order and full metadata source reviewed separately.',
    evaluatorCalls=0, originalCalls=0, newExpectationsWritten=False,
)
Path(__file__).with_name('hand-review.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
