from pathlib import Path
import collections,hashlib,json,struct,subprocess
P=Path(__file__).resolve().parent
ROOT=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg')
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_bytes())
def equal(a,b):
 if type(b) in (int,float): assert type(a) in (int,float) and struct.pack('>d',a)==struct.pack('>d',b)
 elif isinstance(b,dict):
  assert isinstance(a,dict) and a.keys()==b.keys()
  for k in b: equal(a[k],b[k])
 elif isinstance(b,list):
  assert isinstance(a,list) and len(a)==len(b)
  for x,y in zip(a,b): equal(x,y)
 else: assert type(a) is type(b) and a==b
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()=='c24d9ca277a75c3b37c3bd0b0e8a807a4f03f77a'
assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
summary={'sourceHead':'c24d9ca277a75c3b37c3bd0b0e8a807a4f03f77a','savedOnly':True,'stages':{}}
add=read(P/'custody-test-context-addition.json')['stages']
for v in ['nim','positive','bad-card']:
 base=P/v;s=base/'source';before=read(base/'prepared-source.json'); changes=[]
 for rel,meta in before.items():
  q=s/rel;assert q.is_file()
  if h(q)!=meta['sha256']: changes.append(rel)
 assert changes==['packages/axon/src/xeto/aceiot.oba/funcs.xeto']
 added={r['path']:r for r in next(x for x in add if x['variant']==v)['addedUnchangedMetadata']}
 actual={q.relative_to(s).as_posix() for q in s.rglob('*') if q.is_file() and not {'__pycache__','build','lib','.pytest_cache'}.intersection(q.relative_to(s).parts)}
 assert actual-set(before)==set(added)
 for rel,meta in added.items(): assert h(s/rel)==meta['sha256']==h(ROOT/rel)
 artifacts=read(base/'actual-build-artifacts.json')
 for rel,meta in artifacts.items(): assert h(s/'packages/axon'/rel)==meta['sha256']
 assert h(s/'packages/axon/src/xeto/aceiot.oba/funcs.xeto')==artifacts['src/xeto/aceiot.oba/funcs.xeto']['sha256']
 cards=read(base/'card-deltas.json')
 for row in cards: assert h(s/row['path'])==row['after'] and h(ROOT/row['path'])==row['before']
 assert all(read(ROOT/row['path'])['implementations']['axon']['status']=='not_implemented' for row in cards)
 summary['stages'][v]={'beforeEntries':len(before),'changedOnlyGeneratedFuncs':changes,'unchangedAddedCustodyContext':len(added),'artifacts':artifacts,'cardDeltaCount':len(cards)}
s=P/'positive/source';report=read(P/'normal59-first.json');rows=report['results']
pairs=[(r['ruleId'],r['caseId']) for r in rows];assert len(pairs)==len(set(pairs))==1769
expected=[]
for q in sorted((s/'rules').rglob('card.yaml')):
 card=read(q)
 if card['implementations']['axon']['status']!='not_implemented':
  expected += [(card['id'],read(case)['id']) for case in sorted(q.parent.glob('vectors/*/case.json'))]
assert collections.Counter(expected)==collections.Counter(pairs)
assert all(r['pass'] is True and r['differences']==[] and r['level']==2 for r in rows)
counts=collections.Counter(r['ruleId'] for r in rows);assert len(counts)==59
apar=[p for p in pairs if p[0].startswith('apar.')];assert len(apar)==351 and len({x[0] for x in apar})==28
folders=list((s/'packages/axon/build').glob('apar-normal-*'));assert len(folders)==1;f=folders[0]
saved=list(f.glob('*/*/actual-native.json'));assert len(saved)==351
captures=[]
for name in ['python','rust']:
 cap=read(s/f'docs/evidence/apar-r-native-20261216/_generated/{name}-frozen351.json')
 if isinstance(cap,dict):cap=cap['results']
 captures.append({(r['ruleId'],r['caseId']):r['output'] for r in cap})
manifest=read(s/'docs/evidence/apar-axon-private-source-20261216/_generated/cases351.json')
for row in manifest:
 d=f/row['ruleId']/row['caseId']; a=read(d/'actual-native.json');assert set(a)=={'raw','confirmed','summary','diagnostics','timeline'}
 for item in row['files']:
  q=s/item['path'];assert h(q)==item['sha256'];assert h(d/q.name)==item['sha256']
 e=read(d/'expected.json');equal({k:a[k] for k in e},e)
 for cap in captures:equal(a,cap[(row['ruleId'],row['caseId'])])
canonical=read(P/'normal59-first-generated/actual.json');assert len(canonical)==1005
source=[json.loads(line) for line in (P/'normal59-first-generated/source-actual.jsonl').read_text().splitlines()];assert len(source)==413
assert len({(r['ruleId'],r['caseId']) for r in source})==413
for r in source:assert {'default','captured'}<=r.keys()
summary.update({'normal':{'uniqueRules':len(counts),'uniqueCases':len(pairs),'pass':1769,'perRule':dict(sorted(counts.items())),'reportSha256':h(P/'normal59-first.json'),'aparOriginalThreeFieldsAndBothFullFiveFieldCapturesCompared':351,'canonicalParsedFullBodies':1005,'sourceParsedDefaultAndCapturedPairs':413},'scopeLimits':['Full-five-field Python/Rust captures are regression references; independent original expected files own raw/confirmed/summary only.','Existing old Source transport fixed source-batch labels overwrite earlier raw chunk logs. All413 parsed default/captured pairs retained; do not claim all413 raw streams saved.','First prepared pytest failed because ordinary stage omitted30 unchanged R custody metadata files; preserved first152pass/28fail/29error, corrected209pass. No scientific source/library rebuild for correction.','Only physical positive stage claims59/1769. Real production28 remain NIM.','No timing, public card admission, or global report refresh.']})
(P/'saved-check-receipt.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'result':'PASS','rules':59,'cases':1769,'aparFullSaved':351,'sourceStable':True,'primaryClean':True}))
