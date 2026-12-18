"""Additional literal carrier envelopes; no source/candidate evaluation."""
from pathlib import Path
import copy
import hashlib
import json
ROOT=Path(__file__).parent;BASE=ROOT/'full-hand28-corrected1'
OUT=ROOT/'domain-hand-carriers-first';OUT.mkdir(exist_ok=False)
records=[];role='outdoor_air_intake_temperature'
def load(case,kind):
 return [json.loads((BASE/case/(kind+'-'+lane+'.json')).read_bytes()) for lane in ['request','expected']]
def save(name,p,e,s,t,hand):
 folder=OUT/name;folder.mkdir()
 for kind,pair in [('pandas',(p,e)),('sql',(s,t))]:
  for lane,value in zip(['request','expected'],pair):
   raw=(json.dumps(value,indent=2,ensure_ascii=True,allow_nan=False)+'\n').encode()
   f=folder/(kind+'-'+lane+'.json');f.write_bytes(raw)
   records.append(dict(path=f.relative_to(OUT).as_posix(),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
 (folder/'HAND.md').write_text(hand+'\n')

p,e=load('sv-range-healthy','pandas');s,t=load('sv-range-healthy','sql')
p['frames'][0]['columns'][role]['values']=[-0.0,-0.0,-0.0]
e['results'][0]['plotSeries'][role]=[-0.0,-0.0,-0.0]
for r in s['relations']['sensor_history']:r['value']={'kind':'binary64','bits':'8000000000000000'}
save('negative-zero-ingress',p,e,s,t,'The lower limit is0; -0 is numerically equal, never outside. Original pandas float64 plot data preserves input sign; SQL typed ingress must retain8000000000000000 (calibration separately). No assertion is made about arbitrary MAX/mean zero-tie signs; SQL NUMERIC aggregate zero has no negative sign.')

p,e=load('sv-range-healthy','pandas');s,t=load('sv-range-healthy','sql')
p['frames'][0]['columns'][role]=dict(dtype='object',values=['bad','bad','bad'])
e['results'][0]['plotSeries'][role]=['bad','bad','bad']
m=e['results'][0]['result']['metrics'];m['sv_sweep_evidence']=[];m['sv_sweep_confirmed_roles']={}
s['relations']['sensor_history'][0]['value']='bad'
t=dict(profileId=s['profileId'],policyId=t['policyId'],error=dict(code='invalid_input',path='/relations/sensor_history/0/value',message='Expected a DOUBLE cell or null'))
save('nonnumeric-text-carrier',p,e,s,t,'Raw object strings satisfy original pandas generic .notna guard; pd.to_numeric(errors=coerce) leaves no assessed values, so PASS/0 with empty sweep evidence. Plot strings remain exact. Typed SQL wire rejects text as a DOUBLE value; this prospective wire guard is NOT an original-query evaluation.')

p,e=load('sv-range-fault','pandas');s,t=load('sv-range-fault','sql')
index=dict(kind='non_datetime',dtype='int64',values=[1000,2000,3000])
p['frames'][0]['index']=index;e['results'][0]['index']=copy.deepcopy(index)
r=e['results'][0]['result'];m=r['metrics']
r.update(fault_hours=1/6,fault_pct=66.67,notes='0.2h fault')
m['active_hours']=.25
for summary in [r['evidence']['confirmed_fault'],m['sv_sweep_confirmed_roles'][role]]:
 summary.update(duration=.25,first=None,last=None,
  fault_intervals=[dict(first='1970-01-01 00:00:00.000001',last='1970-01-01 00:00:00.000002',count=2,duration=.1667)])
ev=m['sv_sweep_evidence'][0]
ev.update(fault_hours=1/6,first_fault_timestamp='1000',last_fault_timestamp='2000')
for i,row in enumerate(s['relations']['history']):row['timestamp_utc']=['2026-01-01T00:00:00+00:00','2026-01-01T00:05:00+00:00','2026-01-01T00:10:00+00:00'][i]
for i,row in enumerate(s['relations']['sensor_history']):row['timestamp_utc']=s['relations']['history'][i]['timestamp_utc']
s['relations']['sweep_series'][0]['window_end']='2026-01-01T00:10:00+00:00'
t['rows'][0].update(fault_hours=1/6,covered_hours=1/6)
save('positional-index-is-not-clock',p,e,s,t,'Numeric labels1000/2000/3000 are NOT elapsed timestamps. Original sweep uses positions0/300/600, two300-second fault holds=1/6h. Generic non-datetime hours counts nominal poll per true row and per active final row:2/3=66.67%; its summary has3*300/3600=.25h. Original sparse_intervals calls pd.Timestamp(integer labels), yielding1970ns-derived labels; direct sweep evidence uses str(integer). Preserve these distinct source artifacts, never label them UTC fault bands. SQL independently receives explicit0/300/600 UTC relations, not those positional labels, and returns1/6h fault/covered.')

(OUT/'MANIFEST.json').write_text(json.dumps(dict(status='UNEXECUTED_LITERAL_CARRIER_HAND',files=records,cases=3,scienceCalls=0),indent=2)+'\n')
print('Frozen three complete carrier pairs; no science calls')
