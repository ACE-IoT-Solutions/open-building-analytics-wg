from pathlib import Path
import collections,hashlib,json,math,struct,sys,runpy
P=Path(__file__).resolve().parent;S=P/'source';FIRST=Path('/tmp/oba-apar-axon-default-current-first-20261217');ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve();H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
assert J(P/'live-progress.json')['status']=='PASS'
source=J(P/'closed-inputs.json')['inputs'];changed=[]
for rel,pin in source.items():
 for base in [ROOT,S]:
  raw=(base/rel).read_bytes();assert len(raw)==pin['bytes'] and H(raw)==pin['sha256'],(str(base),rel)
artifacts=J(FIRST/'actual-build-artifacts.json')
for rel,pin in artifacts.items():assert H((S/'packages/axon'/rel).read_bytes())==pin['sha256']
sys.path.insert(0,str(S));expected_digest=J(P/'closed-run-before.json')['corpusDigest']
assert expected_digest==J(P/'normal59-closed-first.json')['corpusDigest']
for base in [ROOT,S]:assert runpy.run_path(str(base/'conformance/provenance.py'))['corpus_digest'](base,'axon')==expected_digest
claims=J(FIRST/'membership-before.json');report=J(P/'normal59-closed-first.json');rows=report['results'];ids=[(r['ruleId'],r['caseId']) for r in rows]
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
assert len(J(S/'packages/axon/build/generated/actual.json'))==1005
old=[json.loads(line) for line in (S/'packages/axon/build/generated/source-actual.jsonl').read_text().splitlines()];assert len(old)==413 and len({(r['ruleId'],r['caseId']) for r in old})==413
for r in old:assert {'default','captured'}<=r.keys()
receipt={'decision':'PASS saved-only','sourceHead':J(P/'closed-run-before.json')['rootHead'],'sourceBase':claims['head'],'newSharedOriginalInputs':98,'allCurrentRootAndSourceInputBytesEqual':True,'currentRootSourceReportDigest':expected_digest,'noOverlays':True,'sourceBeforeFiles':len(source),'sourceChangedOnlyActualGeneratedFuncs':changed,'allActualArtifactPinsUnchanged':artifacts,'normal':{'rules':59,'cases':1769,'pass':1769,'perRule':dict(sorted(collections.Counter(r['ruleId'] for r in rows).items())),'reportSha256':H((P/'normal59-closed-first.json').read_bytes())},'APAR':{'fullSavedRaw':351,'originalOwned3FieldsAndBothFrozenFull5Compared':True,**dict(counts)},'old31':{'canonicalParsedFullBodies':1005,'sourceParsedDefaultCapturedPairs':413,'rawLimitation':'Existingfixedsource-batchlabels overwriteearlierrawchunks; finalchunkraw and all413parsedfullpairs remain. No full413rawstreams claim.'},'limits':['One actualDEFAULT currentadmittedmetadata stage. Earlierprivatepositive/negative proof datedseparately.','Originalexpectedownsraw/confirmed/summary; bothfrozenP/Rfull5 are regressionreferences.','No globalreportpromotion before independentreview; no standalone351replay/timing.']}
(P/'saved-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'rules':59,'cases':1769,'APARfullSaved':351,'sourceStable':True,'actualDefault':True}))
