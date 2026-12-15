import sys,json,copy,subprocess,hashlib,datetime,math,pathlib
sys.path.insert(0,'/tmp/oba-vpacc-native-production-20261215/packages/python/src')
import pandas as pd
from open_building_analytics import evaluate_vpacc as evaluate_candidate,VPACCError as Refusal
from open_building_analytics.vpacc import evaluate_request as process
ROOT=pathlib.Path('/tmp/oba-vpacc-native-api-independent-peer-20261215/production-replay')
registry=json.loads(pathlib.Path('/tmp/oba-vpacc-native-blind-contract-20261215/registry.json').read_text())
P=registry['policyId']; F='terminal_air_volume_flow_rate'; S='terminal_active_air_volume_flow_rate_setpoint'; O='terminal_occupied_operation_status'
def binding(channel='vpacc.airflow'):
 r=next(r for r in registry['channels'] if r['channel']==channel)
 flags={'vpacc.airflow':['pressureIndependent'],'vpacc.zone-temperature':['usableHeating'],'vpacc.reheat-differential':['reheatInstalled','dischargeSensorInstalled']}[channel]
 b=dict(policyId=P,channel=channel,hardwareId='01',structural=dict.fromkeys(flags,True),occupancyEncoding={'kind':'boolean'},roles={k:{'column':v,'unit':r['roleUnits'][k]} for k,v in r['roles'].items()},calibration=dict(hardwareId='01',channel=channel,errorDefinition=r['errorDefinition'],quantity=r['quantity'],unit=r['errorUnit'],cadenceSeconds=60,mu=0,sigma=1,kPlus=0,kMinus=0,hPlus=1,hMinus=1,provenance=dict(kind='educational-hand-fixture',trainingInterval='toy-independent',estimator='hand arithmetic')))
 if 'reheat' in channel:b['temperaturePair']=dict(kind='own-reheat-path',description='own upstream/downstream path',servingAhuId=None)
 return b
def frame(n=1,channel='vpacc.airflow'):
 b=binding(channel);return dict(timestamps=[f'2026-01-01T{i//60:02d}:{i%60:02d}:00Z' for i in range(n)],equipment_ids=['01']*n,columns={r['column']:[True if k=='occupied' else 0.0]*n for k,r in b['roles'].items()})
def request(n=1,channel='vpacc.airflow'):return dict(ruleId=channel,frame=frame(n,channel),vpaccBinding=binding(channel))
cases=[]
def add(name,q,expected):cases.append((name,q,expected))
add('unknown-id-opaque',dict(ruleId='vpacc.alias',frame=None,params=False,vpaccBinding=None),['unknown_rule','/ruleId'])
q=request();q.update(params={'coverageFloor':True},vpaccBinding=None);add('params-before-opaque',q,['invalid_parameter','/params/coverageFloor'])
q=request();q['frame']=None;q['vpaccBinding'].update(structural={'pressureIndependent':False},roles=False,calibration=4);add('structural-opaque',q,'structural_unavailable')
q=copy.deepcopy(q);q['vpaccBinding']['a/b~c']=None;add('common-extra-before-structural',q,['invalid_configuration','/vpaccBinding/a~1b~0c'])
q=request();q['vpaccBinding']['roles']['flow']['unit']='bad';q['vpaccBinding']['calibration']=None;add('role-before-calibration',q,['invalid_binding','/vpaccBinding/roles/flow/unit'])
q=request();del q['frame']['columns'][F];q['frame']['timestamps']=['bad'];add('missing-role-before-clock',q,['missing_column','/frame/columns/'+F])
q=request();q['frame'].update(timestamps=['bad'],equipment_ids=['1']);add('identity-before-clock',q,['invalid_binding','/frame/equipment_ids/0'])
for name,stamp,expected in [('calendar-year-1','0001-01-01T00:00:00Z','no_active_time'),('calendar-year-9999','9999-12-31T23:59:59.999999Z','no_active_time'),('negative-zero-zone','2026-01-01T00:00:00-00:00',['invalid_timestamp','/frame/timestamps/0']),('fraction-nonzero-beyond-micro','2026-01-01T00:00:00.0000001Z',['invalid_timestamp','/frame/timestamps/0']),('fraction-zero-beyond-micro','2026-01-01T00:00:00,000001000Z','no_active_time')]:
 q=request();q['frame']['timestamps']=[stamp];add(name,q,expected)
q=request(2);q['frame']['timestamps'][1]='2026-01-01T00:01:00.000001Z';add('off-grid',q,['invalid_timestamp','/frame/timestamps/1'])
q=request(2);q['frame']['columns'][F]=['__HUGE__']*2;add('warmup-unused-poison',q,'occupied_warmup')
q=request(2);q['frame']['columns'][F]=['__HUGE__']*2;q['frame']['columns'][O]=[False]*2;add('unoccupied-unused-poison',q,'unoccupied')
q=request();q['vpaccBinding']['structural']['pressureIndependent']=False;q['frame']['columns'][F]=['__HUGE__'];add('wire-huge-ignored',q,'structural_unavailable')
q=request(62,'vpacc.reheat-differential');q['frame']['columns']['terminal_reheat_position_command']=[1]*62
for k in ['terminal_reheat_entering_air_temperature_reference','terminal_reheat_leaving_air_temperature_reference']:q['frame']['columns'][k]=['__HUGE__']*62
add('forced-open-unused-poison',q,'rawFalseErrorZeroZNullAt60')
q=request(62);q['frame']['columns'][F]=[1.7e308]*62;q['frame']['columns'][S]=[-1.7e308]*62;add('finite-error-overflow',q,'nullErrorAndZResetAt60')
q=request(62);q['frame']['columns'][F]=[1]*62;q['vpaccBinding']['calibration']['sigma']=5e-324;add('finite-normalization-overflow',q,'finiteErrorNullZResetAt60')
q=request(63);q['frame']['columns'][F]=[1e308]*63;add('finite-accumulator-overflow',q,'finiteErrorFiniteZAtomicResetAt61')
wire='\n'.join(json.dumps(q).replace('"__HUGE__"','1e999') for _,q,_ in cases)+'\n'
(ROOT/'requests.jsonl').write_text(wire)
outputs=[]; errors=[]
for i,((name,q,e),line) in enumerate(zip(cases,wire.splitlines())):
 path=ROOT/f'rust-request-{i}.json';path.write_text(line)
 one=subprocess.run(['/tmp/oba-vpacc-native-production-20261215/target/debug/oba-cli','vpacc','--rule',q['ruleId'],'--request',str(path)],text=True,capture_output=True)
 outputs.append(one.stdout);errors.append(one.stderr)
rust=type('Receipt',(),{'stdout':''.join(outputs),'stderr':''.join(errors)})()
(ROOT/'rust-first-stdout.jsonl').write_text(rust.stdout);(ROOT/'rust-first-stderr.log').write_text(rust.stderr)
rustout=[json.loads(s) for s in rust.stdout.splitlines()]
pyout=[process(line) for line in wire.splitlines()];(ROOT/'python-first-stdout.jsonl').write_text('\n'.join(json.dumps(v) for v in pyout)+'\n')
def check(v,e):
 if isinstance(e,list):return v.get('error')==dict(zip(['code','path'],e))
 if e in ['structural_unavailable','no_active_time','occupied_warmup','unoccupied']:return v.get('summary',{}).get('reason')==e
 d=v['diagnostics'];i=61 if e=='finiteErrorFiniteZAtomicResetAt61' else 60
 if e=='rawFalseErrorZeroZNullAt60':return v['raw'][i] is False and d['error'][i]==0 and d['normalizedScore'][i] is None and d['rowReason'][i] is None and d['resetReasons'][i]==['commanded_open_reset']
 return v['raw'][i] is None and d['rowReason'][i]=='arithmetic_unavailable' and d['upperCusum'][i]==d['lowerCusum'][i]==0 and d['error'][i]==(None if e=='nullErrorAndZResetAt60' else 1e308 if i==61 else 1) and d['normalizedScore'][i]==(1e308 if i==61 else None) and not d['upperCrossing'][i] and not d['lowerCrossing'][i]
results=[]
for lang,values in [('python-wire',pyout),('rust-wire',rustout)]:
 for (name,_,e),v in zip(cases,values):results.append(dict(language=lang,name=name,passed=check(v,e),expected=e,actual=v if not check(v,e) else None))
# Native Python DataFrame only. Opaque cells fail if invoked numerically.
class Poison:
 def __float__(self):raise RuntimeError('UNEXPECTED NUMERIC CELL ACCESS')
 def __bool__(self):raise RuntimeError('UNEXPECTED TRUTH CELL ACCESS')
def native(q,index=None):
 f=q['frame'];df=pd.DataFrame({**f['columns'],'equipment_id':f['equipment_ids']},index=pd.Index(f['timestamps'] if index is None else index,dtype=object))
 try:return evaluate_candidate(q['ruleId'],df,q.get('params'),vpacc_binding=q['vpaccBinding'])
 except Refusal as exc:return {'error':{'code':exc.code,'path':exc.path}}
for name,index,e in [('original-index-no-timestamp-fallback',['bad'],['invalid_timestamp','/frame/timestamps/0']),('index-nanosecond',pd.DatetimeIndex(['2026-01-01T00:00:00.000000001Z']),['invalid_timestamp','/frame/timestamps/0']),('index-microsecond',pd.DatetimeIndex(['2026-01-01T00:00:00.000001Z']),'no_active_time')]:
 q=request();q['frame']['columns']['timestamp_utc']=['2026-01-01T00:00:00Z'];v=native(q,index);results.append(dict(language='python-native',name=name,passed=check(v,e),actual=v if not check(v,e) else None))
for name,base,e in cases:
 if name in ['warmup-unused-poison','unoccupied-unused-poison','forced-open-unused-poison']:
  q=copy.deepcopy(base)
  for values in q['frame']['columns'].values():
   for i,x in enumerate(values):
    if x=='__HUGE__':values[i]=Poison()
  v=native(q);results.append(dict(language='python-native',name=name,passed=check(v,e)))
q=request(62);df=pd.DataFrame({**q['frame']['columns'],'equipment_id':q['frame']['equipment_ids']},index=pd.Index(q['frame']['timestamps'],dtype=object));before=df.copy(deep=True);bb=copy.deepcopy(q['vpaccBinding']);v=evaluate_candidate(q['ruleId'],df,vpacc_binding=q['vpaccBinding']);original=copy.deepcopy(v);v['raw'][60]=True;v['diagnostics']['upperCusum'][60]=999
v2=evaluate_candidate(q['ruleId'],df,vpacc_binding=q['vpaccBinding']);results.append(dict(language='python-native',name='returned-binding-tamper',passed=v2==original));results.append(dict(language='python-native',name='input-immutable',passed=df.equals(before) and q['vpaccBinding']==bb))
(ROOT/'first-results.json').write_text(json.dumps(results,indent=2));print(json.dumps({'total':len(results),'passed':sum(x['passed'] for x in results),'failures':[x for x in results if not x['passed']]},indent=2))
