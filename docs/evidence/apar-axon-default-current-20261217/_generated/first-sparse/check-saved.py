from pathlib import Path
import collections,hashlib,json,math,struct
P=Path(__file__).resolve().parent;S=P/'source';H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
assert J(P/'live-progress.json')['status']=='PASS'
source=J(P/'source-before.json');changed=[]
for rel,pin in source.items():
 b=(S/rel).read_bytes()
 if H(b)!=pin['sha256']:changed.append(rel)
assert changed==['packages/axon/src/xeto/aceiot.oba/funcs.xeto'],changed
current={q.relative_to(S).as_posix() for q in S.rglob('*') if q.is_file() and not {'__pycache__','build','lib'}.intersection(q.relative_to(S).parts)};assert current==set(source)
artifacts=J(P/'actual-build-artifacts.json')
for rel,pin in artifacts.items():assert H((S/'packages/axon'/rel).read_bytes())==pin['sha256']
assert H((S/'packages/axon/src/xeto/aceiot.oba/funcs.xeto').read_bytes())==artifacts['src/xeto/aceiot.oba/funcs.xeto']['sha256']
claims=J(P/'membership-before.json');report=J(P/'normal59-first.json');rows=report['results'];ids=[(r['ruleId'],r['caseId']) for r in rows]
assert len(ids)==len(set(ids))==1769 and set(ids)=={tuple(x) for x in claims['pairs']};assert all(r['pass'] is True and r['level']==2 and r['differences']==[] for r in rows)
assert len({a for a,b in ids})==59 and sum(a.startswith('apar.') for a,b in ids)==351
counts=collections.Counter()
def same(a,b,path=''):
 if type(b) in (int,float):
  assert type(a) in (int,float) and math.isfinite(a) and math.isfinite(b) and struct.pack('>d',a)==struct.pack('>d',b),(path,a,b);counts['numbers']+=1;counts['negativeZero']+=int(b==0 and math.copysign(1,b)<0)
 elif type(b) is dict:
  assert type(a) is dict and a.keys()==b.keys(),path
  for k in b:same(a[k],b[k],path+'/'+k)
 elif type(b) is list:
  assert type(a) is list and len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):same(x,y,path+'/'+str(i))
 else:assert type(a) is type(b) and a==b,(path,a,b)
folders=list((S/'packages/axon/build').glob('apar-normal-*'));assert len(folders)==1;f=folders[0];manifest=J(S/'docs/evidence/apar-axon-private-source-20261216/_generated/cases351.json');assert len(manifest)==351
captures=[]
for name in ['python','rust']:
 c=J(S/f'docs/evidence/apar-r-native-20261216/_generated/{name}-frozen351.json');c=c['results'] if type(c)is dict else c;captures.append({(r['ruleId'],r['caseId']):r['output'] for r in c})
for row in manifest:
 d=f/row['ruleId']/row['caseId'];actual=J(d/'actual-native.json');assert set(actual)=={'raw','confirmed','summary','timeline','diagnostics'}
 for rec in row['files']:
  q=S/rec['path'];assert H(q.read_bytes())==rec['sha256'] and (d/q.name).read_bytes()==q.read_bytes()
 e=J(d/'expected.json');same({k:actual[k] for k in e},e)
 for c in captures:same(actual,c[(row['ruleId'],row['caseId'])])
assert len(list(f.glob('*/*/actual-native.json')))==351
assert len(J(P/'normal59-first-generated/actual.json'))==1005
old=[json.loads(line) for line in (P/'normal59-first-generated/source-actual.jsonl').read_text().splitlines()];assert len(old)==413 and len({(r['ruleId'],r['caseId']) for r in old})==413
for r in old:assert {'default','captured'}<=r.keys()
receipt={'decision':'PASS saved-only','sourceHead':claims['head'],'noOverlays':True,'sourceBeforeFiles':len(source),'sourceChangedOnlyActualGeneratedFuncs':changed,'allActualArtifactPinsUnchanged':artifacts,'normal':{'rules':59,'cases':1769,'pass':1769,'perRule':dict(sorted(collections.Counter(r['ruleId'] for r in rows).items())),'reportSha256':H((P/'normal59-first.json').read_bytes())},'APAR':{'fullSavedRaw':351,'originalOwned3FieldsAndBothFrozenFull5Compared':True,**dict(counts)},'old31':{'canonicalParsedFullBodies':1005,'sourceParsedDefaultCapturedPairs':413,'rawLimitation':'Existingfixedsource-batchlabels overwriteearlierrawchunks; finalchunkraw and all413parsedfullpairs remain. No full413rawstreams claim.'},'limits':['One actualDEFAULT currentadmittedmetadata stage. Earlierprivatepositive/negative proof datedseparately.','Originalexpectedownsraw/confirmed/summary; bothfrozenP/Rfull5 are regressionreferences.','No globalreportpromotion before independentreview; no standalone351replay/timing.']}
(P/'saved-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'rules':59,'cases':1769,'APARfullSaved':351,'sourceStable':True,'actualDefault':True}))
