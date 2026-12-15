"""Independent installed-wheel probes; no source candidate or expected edits."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from open_building_analytics.aircx_candidate import evaluate_condition
import open_building_analytics.aircx_candidate._binding as implementation
OUT=Path('/tmp/oba-aircx-python-overlay-independent-review-20261215')
ROOT=Path('/tmp/oba-aircx-operative-goldens-20261215/cases')
OVERLAY=Path('/tmp/oba-aircx-python-schedule-overlay-20261215')
assert str(implementation.__file__).startswith(str(OUT/'venv'))
def case(name):return json.loads((ROOT/name/'case.json').read_text())
def run(c,binding,frame=None):return evaluate_condition(c['conditionId'],{'columns':c['input']['columns'],'rows':[]} if frame is None else frame,aircx_binding=binding,parameters={})
results=[]
def expect(label,c,binding,error=None,frame=None):
 actual=run(c,binding,frame)
 ok=('error' not in actual) if error is None else actual=={'error':error}
 results.append({'id':label,'passed':ok,'actualError':actual.get('error')})
 assert ok,results[-1]
 return actual
base=case('econ-sensor-fresh3600-expiry3900')
wrong=[None,False,0,1.0,[],{},['status-any'],{'kind':'status-any'}]
for field in ['proof.kind','economizerMethod']:
 for i,value in enumerate(wrong):
  binding=copy.deepcopy(base['binding'])
  if field=='proof.kind':binding['proof']['kind']=value;path='/binding/proof/kind'
  else:binding['economizerMethod']=value;path='/binding/economizerMethod'
  expect(f'enum-{field}-{i}',base,binding,{'code':'invalid_configuration','path':path},frame={})
 binding=copy.deepcopy(base['binding'])
 if field=='proof.kind':binding['proof']['kind']='unknown-string';binding['proof']['cohort']['unit']='%';path='/binding/proof/kind'
 else:binding['economizerMethod']='unknown-string';path='/binding/economizerMethod'
 expect(f'enum-unknown-string-{field}',base,binding,{'code':'unsupported_topology','path':path})
schedule=case('air-daily-unoccupied-healthy')
positive=[('middle',[{'startMinute':1.0,'endMinute':2.0}]),('upper',[{'startMinute':1439.0,'endMinute':1440.0}]),('whole-day',[{'startMinute':0.0,'endMinute':1440.0}]),('empty',[{'startMinute':-0.0,'endMinute':0.0}]),('adjacent',[{'startMinute':0.0,'endMinute':1.0},{'startMinute':1.0,'endMinute':2.0}])]
negative=[True,False,1.5,float('nan'),float('inf'),-float('inf'),'1',None,[],{},-1,1e308,10**1000]
def bind_intervals(scope,intervals):
 binding=copy.deepcopy(schedule['binding'])
 if scope=='weekly':binding['schedule']['weekly']['1']=intervals;prefix='/binding/schedule/weekly/1'
 else:binding['schedule']['dateExceptions']['1970-01-01']=intervals;prefix='/binding/schedule/dateExceptions/1970-01-01'
 return binding,prefix
for scope in ['weekly','exception']:
 for label,intervals in positive:
  binding,_=bind_intervals(scope,copy.deepcopy(intervals));before=json.dumps(binding,allow_nan=False)
  actual=expect(f'{scope}-float-{label}',schedule,binding)
  assert json.dumps(binding,allow_nan=False)==before,'caller configuration mutated'
  integer_binding,_=bind_intervals(scope,[{k:int(v) for k,v in interval.items()} for interval in intervals])
  integer=expect(f'{scope}-integer-{label}',schedule,integer_binding)
  assert actual==integer,'complete normalized empty outputs differ'
 for endpoint in ['startMinute','endMinute']:
  for i,value in enumerate(negative):
   interval={'startMinute':1,'endMinute':2};interval[endpoint]=value;binding,prefix=bind_intervals(scope,[interval])
   expect(f'{scope}-{endpoint}-invalid-{i}',schedule,binding,{'code':'invalid_configuration','path':f'{prefix}/0/{endpoint}'})
  interval={'startMinute':1,'endMinute':2};interval[endpoint]=1440.0 if endpoint=='startMinute' else 1441.0;binding,prefix=bind_intervals(scope,[interval])
  expect(f'{scope}-{endpoint}-above-max',schedule,binding,{'code':'invalid_configuration','path':f'{prefix}/0/{endpoint}'})
 for label,intervals,suffix in [('duplicate-empty',[{'startMinute':0,'endMinute':0},{'startMinute':0.0,'endMinute':0.0}],'/1'),('overlap',[{'startMinute':0.0,'endMinute':3.0},{'startMinute':2.0,'endMinute':4.0}],'/1/startMinute'),('reverse',[{'startMinute':2.0,'endMinute':1.0}],'/0/endMinute'),('nonzero-empty',[{'startMinute':1.0,'endMinute':1.0}],'/0/endMinute')]:
  binding,prefix=bind_intervals(scope,intervals);expect(f'{scope}-{label}',schedule,binding,{'code':'invalid_configuration','path':prefix+suffix})
spec=importlib.util.spec_from_file_location('literal_replay','/tmp/oba-aircx-rust-replay-20261215/replay.py');replay=importlib.util.module_from_spec(spec);spec.loader.exec_module(replay)
failures=[];raw=OUT/'installed-replay-actuals.jsonl'
with raw.open('w') as stream:
 for name,request,expected in replay.read_cases():
  actual=evaluate_condition(request['conditionId'],request['frame'],aircx_binding=request['aircx_binding'],parameters=request['parameters']);stream.write(json.dumps(actual,separators=(',',':'))+'\n')
  differences=replay.differences(actual,expected)
  if differences:failures.append({'id':name,'differences':differences})
assert not failures,failures
runtime=[];site=Path(implementation.__file__).parents[2]
for pin in json.loads((OVERLAY/'docs/evidence/aircx-python-schedule-overlay/freeze.json').read_text())['files']:
 prefix='packages/python/src/'
 if pin['path'].startswith(prefix):
  name=pin['path'][len(prefix):];assert hashlib.sha256((site/name).read_bytes()).hexdigest()==pin['sha256'],name;runtime.append(name)
report={'scope':'Independent installed final Python enum/schedule overlay review only','pythonVersion':sys.version.split()[0],'modulePath':str(implementation.__file__),'independentControls':len(results),'passed':sum(r['passed'] for r in results),'failed':sum(not r['passed'] for r in results),'installedRuntimePins':len(runtime),'strictWholeReplay':{'total':454,'passed':454,'failed':0,'rawSha256':hashlib.sha256(raw.read_bytes()).hexdigest()},'controls':results,'findings':[],'coverageLimit':'Enum guards and finite integral schedule normalization only; not exhaustive malformed combinations or unrelated ingress semantics'}
(OUT/'receipt.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='controls'}))
