from pathlib import Path
import builtins,hashlib,io,json,math,pickle,struct
root=Path('/tmp/oba-sensor-json-runtime-observer-traceback1-final1-precall-20261219');first=root/'first';out=Path('/tmp/oba-json40-root-saved-review-20261219')
class Trusted(pickle.Unpickler):
 def find_class(self,module,name):
  if module=='builtins' and name in {'ValueError','TypeError','UnicodeDecodeError'}:return getattr(builtins,name)
  if (module,name)==('json.decoder','JSONDecodeError'):return json.JSONDecodeError
  raise AssertionError((module,name))
def load(path):return Trusted(io.BytesIO(path.read_bytes())).load()
def equal(a,b):
 assert type(a) is type(b)
 if type(a) is dict:
  assert a.keys()==b.keys()
  for k in a:equal(a[k],b[k])
 elif type(a) is list:
  assert len(a)==len(b)
  for x,y in zip(a,b):equal(x,y)
 else:assert a==b
scalar_count=0
def graph(value,g):
 nodes={n['object']:n for n in g['nodes']}
 def check(v,key):
  global scalar_count
  n=nodes[key];t=type(v);assert n['type']==t.__module__+'.'+t.__qualname__
  if v is None:assert n['kind']=='None'
  elif t is bool:assert n['kind']=='Boolean' and n['value'] is v
  elif t is int:assert n['kind']=='Integer' and n['hex']==hex(v) and n['bitLength']==v.bit_length() and n['negative']==(v<0)
  elif t is float:assert n['kind']=='Float' and n['binary64Bits']==struct.pack('>d',v).hex() and n['isNaN']==math.isnan(v) and n['isInfinite']==math.isinf(v)
  elif t is str:assert n['kind']=='String' and n['text']==v and n['length']==len(v)
  elif t in (bytes,bytearray):assert n['kind']=='Bytes' and n['hex']==bytes(v).hex()
  elif t in (list,tuple):
   assert n['kind']=='Sequence' and len(n['items'])==len(v)
   for x,ref in zip(v,n['items']):check(x,ref)
  elif t is dict:
   assert n['kind']=='Dictionary' and len(n['entries'])==len(v)
   for (k,x),(kr,xr) in zip(v.items(),n['entries']):check(k,kr);check(x,xr)
  elif isinstance(v,BaseException):assert n['kind']=='Exception';check(v.args,n['args'])
  else:raise AssertionError(t.__name__)
  scalar_count+=1
 check(value,g['root'])
plan=json.loads((root/'PLAN.json').read_bytes());complete=json.loads((first/'complete.json').read_bytes());assert len(complete['cases'])==40
assert (complete['conditionalPasses'],complete['unexecuted'],complete['observationsOnly'])==(36,3,1)
post=json.loads((first/'post-custody.json').read_bytes());assert len(post)==7 and all(v is True for v in post.values());assert (first/'stderr').read_bytes()==b''
properties=0;stages=0;errors=0;live=[];used=set();statuses=[]
annotations={'defaultNaNBits','candidateStatus','candidateBoundary','grammar','runtimeOutcome'}
for spec,status in zip(plan['cases'],complete['cases']):
 d=first/f"case-{spec['ordinal']:02}";equal(status,json.loads((d/'complete.json').read_bytes()));assert spec['caseId']==status['caseId']
 events=[json.loads(x) for x in (d/'events.jsonl').read_text().splitlines()];assert events[0]['phase']=='raw-arguments'
 equal(events[0]['actual'],{k:spec[k] for k in ['ordinal','opcode','arguments','context']})
 if status['status']=='UNEXECUTED_POLICY_MISMATCH':
  assert spec['context']['activeIntegerLimit']==0 and status['observed']==4300;assert not list(d.glob('*.pickle'));continue
 for event in events:
  value=event['actual']
  if event['phase'].startswith('live-'):live.append({'caseId':spec['caseId'],'phase':event['phase'],'observed':value})
  if type(value) is dict and 'opaque' in value:
   p=d/value['opaque'];raw=load(p);used.add(p);assert raw['ok'] is value['ok'];equal(raw['warnings'],[]);graph(raw['value'],value['objectGraph']);stages+=1
   if not raw['ok']:
    error=raw['value'];assert value['exception']['sourceType']==type(error).__module__+'.'+type(error).__name__;assert value['exception']['message']==str(error)
    trace=p.with_suffix('.traceback.txt').read_text();assert trace.startswith('Original target traceback') and trace.endswith(type(error).__module__+'.'+type(error).__qualname__+'\n');errors+=1
 actual=next(x['actual'] for x in events if x['phase']=='complete-observations')
 if spec['assertedHandPrediction']:
  assert status['status']=='PASS_CONDITIONAL_HAND_PROPERTIES'
  for k,v in spec['expected'].items():
   if k not in annotations:equal(v,actual[k]);properties+=1
 else:assert status['status']=='OBSERVATION_ONLY_NOT_PASS' and actual['captureOnly'] is True
 statuses.append(status)
context=json.loads((first/'prospective-context.json').read_bytes());assert context['integerLimit']==4300 and context['recursionLimit']==1000 and context['original124ActivePolicyObserved'] is False
assert context['constantBits']['NaN']=='7ff8000000000000'
for p in (first/'context').glob('*.pickle'):load(p);used.add(p)
assert used==set(first.rglob('*.pickle')) and len(used)==95 and stages==92 and errors==13
assert len(list(first.rglob('*.traceback.txt')))==13
context_events=[json.loads(x) for x in (first/'context/events.jsonl').read_text().splitlines()]
hooks=next(e['actual'] for e in context_events if e['phase']=='post-import-live-hooks')
equal(hooks,context['hooks'])
assert hooks=={'parseIntBuiltin':True,'parseFloatBuiltin':True,'objectHookNone':True,'objectPairsHookNone':True,'constantHookName':'__getitem__','constantHookBoundToModuleTable':True,'tableNaNIsModuleNaN':True,'strict':True}
assert context['factory']['type']=='_json.Scanner'
graph(load(first/'context/post-import-raw-default-constants.pickle'),context['defaultConstantsGraph'])
raw_state=load(first/'context/post-import-raw-runtime-state.pickle')
equal(raw_state,{k:context[k] for k in ['integerLimit','recursionLimit','integerInfo']})
live.append({'caseId':'NEW-PROSPECTIVE-CONTEXT','phase':'post-import-live-hooks','observed':hooks})
output_manifest=json.loads(Path('/tmp/oba-json40-first-terminal-metadata-20261219/actual-output-manifest.json').read_bytes())
assert len(output_manifest['files'])==200
assert {str(p.relative_to(first)) for p in first.rglob('*') if p.is_file()}=={x['path'] for x in output_manifest['files']}
for item in output_manifest['files']:
 p=first/item['path'];body=p.read_bytes()
 assert hashlib.sha256(body).hexdigest()==item['sha256'] and len(body)==item['bytes'] and (p.stat().st_mode&0o777)==item['mode']
receipt={'state':'INDEPENDENT_SAVED_RAW_AND_LITERAL_PROPERTIES_PASS','completeOutputFiles':200,'cases':40,'conditionalPasses':36,'unexecutedDisabledPolicy':3,'captureOnlyNotPass':1,'opaquePayloads':len(used),'stageGraphs':stages,'rawGraphOccurrenceChecks':scalar_count,'targetExceptionsWithOriginalTraceback':errors,'literalProperties':properties,'directLiveRecords':len(live),'pickleIdentityInference':False,'postCustody':post,'targetCallsInReview':0,'historical124GetterObserved':False}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');(out/'direct-live-records.json').write_text(json.dumps(live,indent=2)+'\n');print(json.dumps(receipt,indent=2))
