"""Literal two-role MAX/OR worksheet; no scientific/source/candidate calls."""
from pathlib import Path
import copy
import hashlib
import json
ROOT=Path(__file__).parent
BASE=ROOT/'full-hand28-corrected1'
OUT=ROOT/'domain-hand-two-role-first';OUT.mkdir(exist_ok=False)
role='outdoor_air_intake_temperature';zone='zone_air_temperature'
def load(kind):
 return [json.loads((BASE/'sv-range-fault'/(kind+'-'+lane+'.json')).read_bytes()) for lane in ['request','expected']]
p,e=load('pandas');s,t=load('sql');f=p['frames'][0]
f['columns'][role]['values']=[80,20,20]
f['columns'][zone]=dict(dtype='float64',values=[20,80,20])
f['attributes']['units_map'][zone]='degC';f['attributes']['series_ids'][zone]='ZONE-1'
for doc in [f['attributes']['sweep_limits'],s['roleLimits']]:
 entry=next(v for v in doc['roles'] if v['role']==zone);entry.update(lo=0,hi=64,spike_delta=20)
r=e['results'][0]['result'];m=r['metrics'];r.update(fault_hours=.25,notes='0.2h fault')
e['results'][0]['plotSeries']={role:[80,20,20],zone:[20,80,20]}
m['sensors_checked']=[role,zone]
a=m['sv_sweep_evidence'][0];a.update(fault_samples=1,fault_hours=.25,last_fault_timestamp='2026-01-01 00:00:00+00:00')
b=copy.deepcopy(a);b.update(role=zone,series_id='ZONE-1',first_fault_timestamp='2026-01-01 00:15:00+00:00',last_fault_timestamp='2026-01-01 00:15:00+00:00')
m['sv_sweep_evidence']=[a,b]
original=m['sv_sweep_confirmed_roles'][role]
original.update(median=0.0,fault_intervals=[dict(first='2026-01-01 00:00:00+00:00',last='2026-01-01 00:00:00+00:00',count=1,duration=.25)])
second=copy.deepcopy(original);second.update(role=zone,fault_intervals=[dict(first='2026-01-01 00:15:00+00:00',last='2026-01-01 00:15:00+00:00',count=1,duration=.25)])
m['sv_sweep_confirmed_roles'][zone]=second
for i,row in enumerate(s['relations']['sensor_history']):row['value']=[80,20,20][i]
other=[]
for i,row in enumerate(s['relations']['sensor_history']):
 n=copy.deepcopy(row);n.update(series_id='ZONE-1',sensor_role=zone,value=[20,80,20][i]);other.append(n)
s['relations']['sensor_history']+=other
n=copy.deepcopy(s['relations']['sweep_series'][0]);n.update(series_id='ZONE-1',sensor_role=zone);s['relations']['sweep_series'].append(n)
t['rows'][0]['fault_hours']=.25
n=copy.deepcopy(t['rows'][0]);n.update(series_id='ZONE-1',sensor_role=zone);t['rows'].append(n)
files=[]
for kind,pair in [('pandas',(p,e)),('sql',(s,t))]:
 for lane,value in zip(['request','expected'],pair):
  raw=(json.dumps(value,indent=2,ensure_ascii=True,allow_nan=False)+'\n').encode()
  name=kind+'-'+lane+'.json';(OUT/name).write_bytes(raw)
  files.append(dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
(OUT/'MANIFEST.json').write_text(json.dumps(dict(status='UNEXECUTED_LITERAL_TWO_ROLE_HAND',files=files,scienceCalls=0),indent=2)+'\n')
(OUT/'HAND.md').write_text('''# Disjoint role intervals: MAX is not union\n\nBoth roles have explicit0..64degC limits at0,900,1800seconds with proof1.\nOAT80,20,20 faults only its first900seconds; zone20,80,20 faults only\nits second900seconds. Each has900/3600=0.25h fault and1800/3600=0.5h\ncovered. Pandas ORs masks toTTF/count2 and its generic percentage is100;\nits separately overridden global sweep hours are MAX(0.25,0.25)=0.25,\nnot the0.5h union. SQL returns two distinct point rows0.25/0.5 each,\nnot a new equipment aggregate. Every result/evidence/plot field is owned.\nOriginal28 and earlier13 domain fixtures remain unchanged; no calls.\n''')
print('Frozen complete disjoint-two-role envelopes, both profiles; no calls')
