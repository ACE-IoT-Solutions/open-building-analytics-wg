"""Literal domain envelopes, built from full independent hand proposals only.
No upstream/candidate imports or scientific functions are evaluated.
"""
from pathlib import Path
import copy
import hashlib
import json

ROOT=Path(__file__).parent
BASE=ROOT/'full-hand28-corrected1'
OUT=ROOT/'domain-hand-first';OUT.mkdir(exist_ok=False)
P='pandas';S='sql'
records=[]
def load(case,which):
    return (json.loads((BASE/case/(which+'-request.json')).read_bytes()),json.loads((BASE/case/(which+'-expected.json')).read_bytes()))
def freeze(name,pair_p,pair_s,facts):
    folder=OUT/name;folder.mkdir()
    for which,pair in [('pandas',pair_p),('sql',pair_s)]:
        for kind,value in zip(['request','expected'],pair):
            raw=(json.dumps(value,indent=2,ensure_ascii=True,allow_nan=False)+'\n').encode()
            file=folder/(which+'-'+kind+'.json');file.write_bytes(raw)
            records.append(dict(path=file.relative_to(OUT).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    (folder/'HAND.md').write_text(facts+'\n')
def skip(expected,status,missing,notes,metrics):
    row=expected['results'][0];old=row['result']
    old.update(status=status,applicable=False,missing_roles=missing,fault_hours=None,fault_pct=None,
        sample_count=0,fault_sample_count=0,metrics=metrics,
        evidence=dict(gate_source=None,proof_quality=None,confirmed_fault=None),notes=notes)
    row.update(raw=None,confirmed=None,plotSeries={},debug=None)

role='outdoor_air_intake_temperature'
for missing in [False,True]:
    p,e=load('sv-range-healthy',P);s,t=load('sv-range-healthy',S)
    p['frames'][0]['columns'][role]['values']=[80,80,80]
    p['frames'][0]['attributes']['units_map']={} if missing else {role:'degF'}
    e['results'][0]['plotSeries'][role]=[80,80,80]
    e['results'][0]['result']['metrics']['sv_sweep_evidence']=[]
    e['results'][0]['result']['metrics']['sv_sweep_confirmed_roles']={}
    for row in s['relations']['sensor_history']:row.update(value=80,unit=None if missing else 'degF')
    t['rows'][0].update(fault_hours=None,covered_hours=0.0)
    freeze('range-'+('missing' if missing else 'wrong')+'-unit',(p,e),(s,t),
      'Original generic missing-role guard sees a nonnull allowlisted OAT. Units fail sweep assessability: pandas retains PASS/0 with empty sweep evidence; SQL retains series identity but NULL fault/0 covered. No fabricated NOT_ASSESSED status.')

p,e=load('sv-range-healthy',P);s,t=load('sv-range-healthy',S)
f=p['frames'][0];f['columns']['unknown_sensor']=f['columns'].pop(role)
f['attributes']['units_map']={'unknown_sensor':'degC'}
f['attributes']['series_ids']={'unknown_sensor':'OAT-1'}
skip(e,'SKIPPED_MISSING_ROLES',['any sensor role from sweep list'],
 'SKIPPED — missing roles: any sensor role from sweep list',{})
for row in s['relations']['sensor_history']:row['sensor_role']='unknown_sensor'
for row in s['relations']['sweep_series']:row['sensor_role']='unknown_sensor'
t['rows']=[]
freeze('range-unknown-role-only',(p,e),(s,t),'The original allowlist is exact: nonempty unknown role does not satisfy pandas missing-role guard; SQL value query returns no sensor_series row. No role inferred from sensor/header names.')

p,e=load('sv-stale-fault',P);s,t=load('sv-stale-fault',S)
p['frames'][0]['index']['ticks']=[];p['frames'][0]['columns']={}
p['frames'][0]['attributes']['sweep_series']={role:[1767225600,1767229200]}
e['results'][0]['index']=copy.deepcopy(p['frames'][0]['index'])
skip(e,'SKIPPED_MISSING_ROLES',['any sensor role from sweep list'],
 'SKIPPED — missing roles: any sensor role from sweep list',{})
s['relations']['history']=[];s['relations']['sensor_history']=[]
freeze('stale-declared-empty-fetch',(p,e),(s,t),'Window0..3600 was actually fetched and declared. Pandas whole empty frame is skipped before stale compute. SQL declared series adds its window endpoints without requiring a returned sensor sample/unit, giving1800 fault/3600 covered. t retains complete original hand0.5/1 aggregate, not a manufactured new oracle.')

p,e=load('sv-range-healthy',P);s,t=load('sv-range-healthy',S)
p['frames'][0]['columns']['operating_status']['values']=[None,None,None]
skip(e,'SKIPPED_NO_RUN_PROOF',['operating_status'],
 'SKIPPED (no_run_proof): no status or command of this equipment, or of the equipment feeding it, is bound.',{'skip_reason':'no_run_proof'})
for row in s['relations']['history']:row['operating_status']=None
t['rows'][0].update(fault_hours=None,covered_hours=0.0)
freeze('range-missing-resolved-proof',(p,e),(s,t),'Resolved proof missing is not OFF: original pandas explicitly skips with no_run_proof; SQL emits NULL fault/0 covered. Source fingerprint exists because params resolved before this skip; no fallback to unrelated status is invented.')

p,e=load('sv-range-healthy',P);s,t=load('sv-range-fault',S)
for doc in [p['frames'][0]['attributes']['sweep_limits'],s['roleLimits']]:
    entry=next(v for v in doc['roles'] if v['role']==role);entry.update(lo=0,hi=1.0000001)
p['frames'][0]['columns'][role]['values']=[1.00000005]*3
e['results'][0]['plotSeries'][role]=[1.00000005]*3
for row in s['relations']['sensor_history']:row['value']=1.00000005
freeze('range-six-decimal-override',(p,e),(s,t),'lo0,hi1.0000001: pandas midpoint/halfwidth retains an upper threshold above1.00000005. Original SQL renderer rounds midpoint/halfwidth0.50000005 to0.5 each, upper1.0; each nonfinal hold faults. The separation5e-8 is much larger than binary64 rounding. Pandas0 versus SQL0.5 fault hours, both0.5 eligible hours; no common threshold is substituted.')

p,e=load('sv-range-healthy',P);s,t=load('sv-range-healthy',S)
p['frames'][0]['columns'][role]=dict(dtype='object',values=[True,False,True])
e['results'][0]['plotSeries'][role]=[True,False,True]
# SQL typed DOUBLE relation has no Boolean kind. This is an explicit wire error,
# not a claim about coercing Boolean parameters in an original SQL query.
s['relations']['sensor_history'][0]['value']=True
t=dict(profileId=s['profileId'],policyId=t['policyId'],error=dict(code='invalid_input',path='/relations/sensor_history/0/value',message='Expected a DOUBLE cell or null'))
freeze('range-boolean-carrier',(p,e),(s,t),'Pandas object Boolean values are accepted by pd.to_numeric and lie within0..64; plot values keep Boolean kind. SQL declared DOUBLE wire cell rejects Boolean before backend access; this is the prospective typed transport boundary, not original arbitrary Python-carrier equivalence.')

p,e=load('sv-range-fault',P);s,t=load('sv-range-fault',S)
p['frames'][0]['columns'][role]=dict(dtype='object',values=['80','80','80'])
e['results'][0]['plotSeries'][role]=['80','80','80']
freeze('range-numeric-text-pandas',(p,e),(s,t),'Original pandas object numeric text is coerced only by original science; raw plot strings remain strings. SQL request independently uses the already-typed DOUBLE80 source relation. This is a pair of explicit source representations, not a claim that SQL accepts arbitrary string cells as DOUBLE wire values.')

for sign,bits in [('positive','7ff0000000000000'),('negative','fff0000000000000')]:
    p,e=load('sv-range-fault',P);s,t=load('sv-range-fault',S)
    p['frames'][0]['columns'][role]['values']=[{'kind':'binary64','bits':bits}]*3
    e['results'][0]['plotSeries'][role]=[None,None,None]
    evidence=e['results'][0]['result']['metrics']['sv_sweep_evidence'][0]
    evidence.update(fault_mean=None,fault_min=None,fault_max=None)
    for row in s['relations']['sensor_history']:row['value']={'kind':'binary64','bits':bits}
    freeze('range-'+sign+'-infinity',(p,e),(s,t),'Present infinity is explicitly a hard range fault in pandas; original json_safe maps nonfinite plot/statistics to null without changing fault masks/duration. PostgreSQL typed infinity compares outside the finite range too. Full durations remain finite; no blanket nonfinite-to-missing preprocessing.')

p,e=load('sv-range-healthy',P);s,t=load('sv-range-fault',S)
for i in range(3):
    p['frames'][0]['columns'][role]['values'][i]={'kind':'binary64','bits':'7ff8000000000000'}
    s['relations']['sensor_history'][i]['value']={'kind':'binary64','bits':'7ff8000000000000'}
skip(e,'SKIPPED_MISSING_ROLES',['any sensor role from sweep list'],
 'SKIPPED — missing roles: any sensor role from sweep list',{})
freeze('range-nan-is-not-sql-null',(p,e),(s,t),'Pandas NaN is missing and the all-NaN role skips. PostgreSQL NaN IS NOT NULL and orders above ordinary DOUBLE numbers; original range upper comparison faults its two positive holds. Preserve distinct NaN/NULL transport and policy; no IEEE false-comparison substitution for PostgreSQL.')

p,e=load('sv-range-healthy',P);s,t=load('sv-range-healthy',S)
p['frames']=[];e['results']=[]
s['relations']={'history':[],'sensor_history':[],'sweep_series':[]};t['rows']=[]
freeze('empty-batch',(p,e),(s,t),'Owned public batch has zero frames and SQL has zero relation rows: empty complete result lists. Default native availability still precedes touching the batch, so this is not credit for an unavailable implementation.')

(OUT/'MANIFEST.json').write_text(json.dumps(dict(status='UNEXECUTED_DOMAIN_HAND_PROPOSAL',cases=len(records)//4,files=records,scienceCalls=0,sourceReferenceCalls=0,scope='Each complete pair retains separately declared representation/policy. Boolean SQL error is prospective wire semantics, not an observed upstream exception.'),indent=2)+'\n')
print('Frozen',len(records)//4,'complete domain hand pairs; no scientific calls')
