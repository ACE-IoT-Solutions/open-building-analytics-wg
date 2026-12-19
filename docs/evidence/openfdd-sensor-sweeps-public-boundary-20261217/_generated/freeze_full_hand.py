"""Assemble literal complete-envelope hand proposals; no source/candidate imports.

Science masks/durations are copied from original hand28; added metadata comes
from the separate explicit literal worksheet, not a detector implementation.
Only data formatting, timestamp offsets and deterministic parameter hashes run.
"""
from pathlib import Path
import ast
import copy
from datetime import datetime, timedelta, timezone
from fractions import Fraction
import hashlib
import json

ROOT = Path(__file__).parent
OUT = ROOT/'full-hand28-corrected1'
OUT.mkdir(exist_ok=False)
original = json.loads((ROOT/'hand28.json').read_bytes())
original_sha = hashlib.sha256((ROOT/'hand28.json').read_bytes()).hexdigest()
assert original_sha == '6d5e1d07de90eb5e076947d400d33f6b309e68bc7a6742313758fa597613a169'
sheet = ast.parse((ROOT/'full-hand-metadata.py').read_bytes())
data = {n.targets[0].id:ast.literal_eval(n.value) for n in sheet.body if isinstance(n,ast.Assign)}
assert set(data) == {'ROWS','PARAMS'} and len(data['ROWS']) == 28
role = 'outdoor_air_intake_temperature'
limit_doc = json.loads((ROOT/'upstream/open_fdd/data/sensor_sweep_limits.json').read_bytes())
limit_doc = copy.deepcopy(limit_doc)
entries = [r for r in limit_doc['roles'] if r['role'] == role]
assert len(entries) == 1
entries[0].update(lo=0,hi=64,spike_delta=20)
limit_path = OUT/'role-limits-hand-control.json'
limit_path.write_text(json.dumps(limit_doc,indent=2)+'\n')
origin = datetime(2026,1,1,tzinfo=timezone.utc)
base_ns = 1767225600000000000
pins = []
for row in original['records']:
    n = len(row['values'])
    rule = row['sourceRuleId']
    slug = rule.lower()
    owned = row['expectedOwnedScience']
    generic_hours,active_hours,median,intervals,stats,notes = data['ROWS'][row['id']]
    times = [origin+timedelta(seconds=t) for t in row['clock']['elapsedSeconds']]
    text_times = [str(t) for t in times]
    index = dict(kind='datetime',unit='ns',timezone='UTC',ticks=[str(base_ns+t*1000000000) for t in row['clock']['elapsedSeconds']])
    source_context = dict(require_operational_gates=True,apply_quality=True,skip_weather_merge=False)
    params = row['parametersByPolicy']['pandasExplicitOverrides']
    frame = dict(equipmentId='AHU-1',equipmentKind='ahu',equipmentType='AHU',siteId='',buildingId='',pollSeconds=300,index=index,
      columns={role:dict(dtype='float64',values=row['values']),'operating_status':dict(dtype='float64',values=row['resolvedProof'])},
      attributes=dict(units_map={role:'degC'},series_ids={role:'OAT-1'},sweep_limits=limit_doc,run_proof_resolved=True),weather=None)
    pandas_profile = 'openfdd-'+slug+'-pandas-16b34032-v1'
    pandas_policy = 'openfdd-sensor-sweeps-16b34032-pandas-product-v1'
    request = dict(ruleId='openfdd.'+slug,profileId=pandas_profile,frames=[frame],paramsByRule={rule:params},context=source_context)
    flags = owned['pandasPublishedConfirmed']
    sparse = [dict(first=text_times[a],last=text_times[b],count=b-a+1,duration=duration) for a,b,duration in intervals]
    def summary(name):
        return dict(role=name,count=n,duration=generic_hours,first=text_times[0],last=text_times[-1],
          min=0.0,max=1.0 if any(flags) else 0.0,median=float(median),valid_coverage=1.0,fault_intervals=sparse)
    quality = dict(valid_sample_count=0,invalid_sample_count=0,valid_coverage=0.0,reason_counts={},first_valid_timestamp=None,last_valid_timestamp=None,quality_confidence=1.0,roles={})
    evidence_row = dict(role=role,sensor_type='Temperature',fault_samples=owned['pandasFaultSampleCount'],
      fault_hours=float(Fraction(owned['faultHoursExactRational'])),
      silence_hours=float(Fraction(owned['faultHoursExactRational'])) if rule == 'SV-STALE' else 0.0,
      first_fault_timestamp=text_times[intervals[0][0]] if intervals else None,
      last_fault_timestamp=text_times[intervals[-1][1]] if intervals else None,
      faulted=bool(intervals))
    if stats is not None:
        mean,lo,hi = stats
        evidence_row.update(fault_mean=float(mean),fault_min=float(lo),fault_max=float(hi))
    evidence_row['series_id'] = 'OAT-1'
    metrics = dict(gate_kind='always',gate_applied=False,
      gate_source='always' if rule in ('SV-FLATLINE','SV-SPIKE') else 'disabled',
      active_sample_count=n,active_coverage_pct=100.0)
    if rule != 'SV-STALE': metrics['run_proof_source'] = 'operating_status'
    metrics.update(weather_source='bas',has_web_weather=False,has_bas_oat=True,oa_t_source='bas',
      quality=quality,quality_confidence=1.0,sensors_checked=[role],sv_sweep_evidence=[evidence_row],
      sv_sweep_confirmed_roles={role:summary(role)},total_sample_count=n)
    if rule != 'SV-STALE': metrics['active_hours'] = active_hours
    fingerprint = hashlib.sha1(json.dumps(dict(rule_id=rule,params=data['PARAMS'][rule],gates=True),sort_keys=True).encode()).hexdigest()[:12]
    result = dict(rule_id=rule,equipment_id='AHU-1',site_id='',building_id='',equipment_type='AHU',
      status=owned['pandasStatus'],applicable=True,missing_roles=[],fault_hours=evidence_row['fault_hours'],
      fault_pct=owned['pandasGenericFaultPct'],sample_count=n,fault_sample_count=owned['pandasFaultSampleCount'],
      metrics=metrics,evidence=dict(gate_source=metrics['gate_source'],proof_quality=1.0,confirmed_fault=summary('confirmed_fault')),
      notes=notes,params_fingerprint=fingerprint)
    expected = dict(profileId=pandas_profile,policyId=pandas_policy,results=[dict(result=result,index=index,
      raw=owned['pandasPublishedRaw'],confirmed=flags,plotSeries={role:row['values']},debug=None)])
    sql_profile = 'openfdd-'+slug+'-pg17.12-16b34032-v1'
    sql_request = dict(ruleId='openfdd.'+slug,profileId=sql_profile,parameters=row['parametersByPolicy']['sqlAcceptedTuners'],
      roleLimits=limit_doc,context=dict(timezone='UTC',lcCollate='C',lcCtype='C'),relations=dict(
        history=[dict(equipment_id='AHU-1',timestamp_utc=t.isoformat(),operating_status=v) for t,v in zip(times,row['resolvedProof'])],
        sensor_history=[dict(equipment_id='AHU-1',series_id='OAT-1',sensor_role=role,unit='degC',timestamp_utc=t.isoformat(),value=v) for t,v in zip(times,row['values'])],
        sweep_series=[dict(equipment_id='AHU-1',series_id='OAT-1',sensor_role=role,window_start=times[0].isoformat(),window_end=times[-1].isoformat())]))
    sql_expected = dict(profileId=sql_profile,policyId='openfdd-sensor-sweeps-16b34032-pg17.12-v1',rows=[dict(
      equipment_id='AHU-1',series_id='OAT-1',sensor_role=role,fault_hours=float(Fraction(owned['faultHoursExactRational'])),
      covered_hours=float(Fraction(owned['sqlCoveredHoursExactRational'])))])
    folder = OUT/row['id'];folder.mkdir()
    for name,body in [('pandas-request.json',request),('pandas-expected.json',expected),('sql-request.json',sql_request),('sql-expected.json',sql_expected)]:
        raw = (json.dumps(body,indent=2,ensure_ascii=True,allow_nan=False)+'\n').encode()
        (folder/name).write_bytes(raw)
        pins.append(dict(path=(folder/name).relative_to(OUT).as_posix(),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
(OUT/'MANIFEST.json').write_text(json.dumps(dict(status='UNEXECUTED_FULL_HAND_PROPOSAL_REQUIRES_INDEPENDENT_REVIEW',original28Sha256=original_sha,files=pins,scienceCalls=0),indent=2)+'\n')
print('Frozen28 complete proposed pandas envelopes +28 complete SQL aggregate envelopes,112 request/expected files; no science executed')
