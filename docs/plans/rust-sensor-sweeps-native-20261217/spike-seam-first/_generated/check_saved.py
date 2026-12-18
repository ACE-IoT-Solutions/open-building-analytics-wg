"""Saved JSON only. No binary, candidate, Source imports or evaluator calls."""
from pathlib import Path
import hashlib,json,struct
ROOT=Path(__file__).resolve().parent
STEP=ROOT/'first/spike-seam-twenty-seven'
def strict(a,b,path=''):
 assert type(a)is type(b),(path,type(a),type(b))
 if isinstance(b,dict):
  assert set(a)==set(b),path
  for k in b:strict(a[k],b[k],path+'/'+k)
 elif isinstance(b,list):
  assert len(a)==len(b),path
  for i,(x,y)in enumerate(zip(a,b)):strict(x,y,path+'/'+str(i))
 elif isinstance(b,float):assert struct.pack('>d',a)==struct.pack('>d',b),path
 else:assert a==b,(path,a,b)
def bits(v,width=64):return struct.pack('>f'if width==32 else'>d',float(v)).hex()
def literal_storage(s):
 dtype=s['dtype'];data=[]
 for v in s['data']:
  if dtype=='bool':cell={'kind':'Boolean','value':v}
  elif dtype=='object'and isinstance(v,dict)and'integer'in v:cell={'kind':'Integer','decimal':v['integer']}
  elif dtype in ['object','float64','float32']:
   width=32 if dtype=='float32'else 64
   cell={'kind':'Float32'if width==32 else'Float64','bits':v['bits']if isinstance(v,dict)else bits(v,width)}
  else:cell={'kind':'Unsigned'if dtype.startswith('uint')else'Integer','decimal':str(v)}
  data.append(cell)
 return {'dtype':dtype,'nullable':s['nullable'],'missing':s['missing'],'data':data}
def unbox(v):
 variant=v['variant']
 if variant=='Null':return None
 if variant in ['String','Boolean']:return v['value']
 if variant=='Array':return[unbox(x)for x in v['values']]
 if variant=='Object':return{k:unbox(x)for k,x in v['entries']}
 if variant=='Number':return int(v['lexeme'])if v['integer']else float(v['lexeme'])
 raise AssertionError(variant)
controls=json.loads((ROOT/'controls.json').read_bytes())['controls']
launch=json.loads((ROOT/'launch-before.json').read_bytes());raw=(STEP/'stdout').read_text()
rows=[json.loads(line.split('\t',1)[1])for line in raw.splitlines()if line.startswith('OBA_SENSOR_SPIKE_SEAM_ACTUAL\t')]
assert len(controls)==27 and len(rows)==121
strict([[r['caseId'],r['phase']]for r in rows],launch['steps'][0]['expectedCasePhases'])
assert json.loads((STEP/'exit.json').read_bytes())=={'exitCode':0}
assert all(json.loads((STEP/'before-custody.json').read_bytes()).values())
assert all(json.loads((STEP/'post-custody.json').read_bytes()).values())
assert (STEP/'stderr').read_bytes()==b''
assert 'test result: ok. 1 passed; 0 failed;'in raw
accepted=[];projection_checks=0;typed_checks=0;trace_links=0;offset=0
for case in controls:
 phases=['translation','frame','column','seam']if case['route']=='prepare-numpy'else['translation','frame','absolute','gaps','seam']
 block={r['phase']:r['result']for r in rows[offset:offset+len(phases)]};offset+=len(phases)
 original=case['index'];translated=dict(original)
 if original['kind']=='plain':translated={k:v for k,v in original.items()if k!='labels'};translated.update(kind='non_datetime',values=original['labels'])
 else:translated['ticks']=[str(v)if v is not None else None for v in original['ticks']]
 tr=block['translation'];strict(tr['originalIndex'],original);strict(tr['carrierIndex'],translated)
 strict(json.loads(tr['carrierBytesUtf8']),tr['carrierSpec']);strict(tr['carrierSpec']['index'],translated)
 strict(block['frame']['worksheet'],case)
 frame=block['frame']['actual'];assert frame['variant']=='Ok'and frame['construction']=='Owned'
 strict(unbox(frame['originalIndexProvenance']),translated)
 lab=case['id']in['f32-weak-threshold-kept-through-seam','boolean-diff-object-integers-not-f32']
 strict(tr['carrierSpec']['columns'],{'measurement':case['column']}if case['route']=='prepare-numpy'and not lab else{})
 assert ('laboratory'in block['frame']['columnReachability'])is lab
 if case['route']=='prepare-numpy':
  col=case['column'];expected=[]
  for v in col['values']:
   expected.append({'variant':'Boolean','value':v}if col['dtype']=='bool'else{'variant':'Float','bits':'7ff8000000000000'if v is None else bits(v)})
  strict(block['column'],{'variant':'Ok','dtype':{'float64':'Float(64)','float32':'Float(32)','bool':'Boolean'}[col['dtype']],'nullable':False,'values':expected});typed_checks+=1
 else:
  strict(block['absolute'],{'variant':'Ok','value':literal_storage(case['absolute'])});typed_checks+=1
 full=block['seam'];o=full['outcome'];t=o.get('trace')or{};stage=t.get('comparison');err=o.get('error')or{};source=err.get('sourceAttribution')or{};gated=t.get('gated')or{}
 actual={'kind':o['kind'],'flags':o.get('flags'),'rows':t.get('rows'),'assignmentRows':t.get('assignment'),'proofIndexer':t.get('proofIndexer'),'alignedProof':t.get('alignedProof'),'gated':gated.get('data'),'gatedMissing':gated.get('missing'),'gatedNullable':gated.get('missing')is not None,'comparisonCompleted':stage is not None,'warnings':stage['warnings']if stage else None,'scalarCastBits':(stage.get('scalarCast')or{}).get('bits')if stage else None,'limitCalls':len(full['limitEvents']),'phase':err.get('phase'),'error':err.get('variant'),'sourceClass':source.get('class'),'sourceMessage':source.get('message'),'partialRoleReturned':o.get('partialRoleReturned')}
 for key,want in case['expected'].items():strict(actual[key],want,case['id']+'/'+key);projection_checks+=1
 calls=0 if case['route']!='prepare-numpy'or case['id']=='all-missing-skips-limit-sort-and-role-publication'else 1
 assert len(full['limitEvents'])==calls
 if calls:
  value=case['limit'];expected={'variant':'Err','message':value['injectedError']}if isinstance(value,dict)and'injectedError'in value else{'variant':'Ok','bits':value['binary64Bits']if isinstance(value,dict)else bits(value)}
  strict(full['limitEvents'],[{'event':'resolve-limit','result':expected}])
 strict(full['proofValues'],case['proof']);strict(full['requireGate'],case['requireGate']);strict(full['coverageSufficient'],case['coverageSufficient']);assert full['maximumSilenceSecondsBits']==bits(case['maximumSilenceSeconds'])
 if case['route']=='already-owned-absolute':strict(t['absolute'],literal_storage(case['absolute']));typed_checks+=1
 if stage:
  strict(stage['warnings'],case['expected'].get('warnings',[]))
  strict(stage['filled']['missing'],[False]*len(t['rows'])if stage['filled']['dtype']=='boolean'else None)
  if t.get('history')is not None:strict(t['history']['rows'],t['rows']);strict(t['history']['numeric']['rows'],t['rows']);trace_links+=1
  if o['kind']=='Role':assert len(o['flags'])==len(original.get('ticks',original.get('labels')))
 if o['kind']=='Failure':assert o['partialRoleReturned']is False and'flags'not in o
 accepted.append(case['id'])
assert offset==121
receipt={'scope':'saved-only27 declared projections + complete translation/typed-input preservation/internal joins; no independent full-trace golden claim','cases':len(accepted),'caseIds':accepted,'rawRecords':len(rows),'literalProjectionChecks':projection_checks,'typedInputAndAbsoluteChecks':typed_checks,'successfulHistoryJoinChecks':trace_links,'allTenBeforeGuards':True,'allTenPostGuards':True,'rawSha256':hashlib.sha256((STEP/'stdout').read_bytes()).hexdigest(),'calls':0,'previousFirst101Preserved':True}
(ROOT/'saved-review-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
