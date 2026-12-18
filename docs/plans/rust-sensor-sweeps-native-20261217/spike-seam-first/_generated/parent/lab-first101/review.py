from pathlib import Path
import json,hashlib
B=Path('/tmp/oba-sensor-spike-seam-laboratory1-native-tests-precall-20261218')
D=B/'first/spike-seam-twenty-seven'; R=Path(__file__).parent
j=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/'stdout')=='eda9de24a65c49682d96261ba105eb6c470a638b893492b06be0d36bf4b24419'
assert j(D/'exit.json')=={'exitCode':101}
guards=j(D/'post-custody.json');assert len(guards)==10 and all(v is True for v in guards.values())
rows=[json.loads(l.split('\t',1)[1]) for l in (D/'stdout').read_text().splitlines() if l.startswith('OBA_SENSOR_SPIKE_SEAM_ACTUAL\t')]
controls=j(B/'controls.json')['controls'];assert len(controls)==27 and len(rows)==25
assert [(x['caseId'],x['phase']) for x in rows]==[(c['id'],phase) for c in controls[:8] for phase in ('frame','column','seam')]+[(controls[8]['id'],'frame')]
def get(x,*keys):
 for k in keys:
  if type(x) is not dict:return None
  x=x.get(k)
 return x
def strict(a,b):
 assert type(a) is type(b),(a,b)
 if type(a) is list:
  assert len(a)==len(b)
  for x,y in zip(a,b):strict(x,y)
 elif type(a) is dict:
  assert a.keys()==b.keys()
  for k in a:strict(a[k],b[k])
 else:assert a==b,(a,b)
accepted=[]
paths={'kind':('outcome','kind'),'flags':('outcome','flags'),'rows':('outcome','trace','rows'),'assignmentRows':('outcome','trace','assignment'),'proofIndexer':('outcome','trace','proofIndexer'),'alignedProof':('outcome','trace','alignedProof'),'gated':('outcome','trace','gated','data'),'phase':('outcome','error','phase'),'error':('outcome','error','variant'),'sourceClass':('outcome','error','sourceAttribution','class'),'sourceMessage':('outcome','error','sourceAttribution','message'),'partialRoleReturned':('outcome','partialRoleReturned')}
for i,c in enumerate(controls[:8]):
 full=rows[3*i+2]['result'];projection={k:get(full,*p) for k,p in paths.items()}
 projection['comparisonCompleted']=get(full,'outcome','trace','comparison') is not None
 for k,w in c['expected'].items():strict(projection[k],w)
 accepted.append(c['id'])
assert rows[-1]['result']['actual']=={'variant':'Err','debug':'RawIndex(Shape)'}
assert controls[8]['index']['kind']=='plain' and 'labels' in controls[8]['index']
assert not any(x['caseId']==controls[8]['id'] and x['phase']=='seam' for x in rows)
r={'scope':'Saved first failed laboratory epoch; eight frozen projections only, no full scientific/public qualification','exitCode':101,'rawRecords':25,'acceptedProjectionCaseIds':accepted,'setupFailureCase':controls[8]['id'],'failure':'RawIndex(Shape)','failureSeamReached':False,'unreachedCasesIncludingFailure':19,'allTenPostGuards':True,'stdoutSha256':sha(D/'stdout'),'stderrSha256':sha(D/'stderr'),'noRetry':True}
(R/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
