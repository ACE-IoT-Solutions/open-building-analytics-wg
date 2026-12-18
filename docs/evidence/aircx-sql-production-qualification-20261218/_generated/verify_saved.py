"""Saved-only exact original membership and rich AIRCx bodies; never a candidate call."""
import hashlib,json,struct,sys
from pathlib import Path
B=Path(__file__).parent;ROOT=B/'root-source';sys.path.insert(0,str(ROOT))
NUMERIC={'value','canonicalValue','nominalSourceValue','effectiveWireValue'}
comparisons=0;negative_zero=0
def sha(b):return hashlib.sha256(b).hexdigest()
def loads(raw):return json.loads(raw,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def exact(a,e,path=''):
 global comparisons,negative_zero
 if type(e) is dict:
  assert type(a) is dict and set(a)==set(e),path
  for k in e:exact(a[k],e[k],path+'/'+k)
 elif type(e) is list:
  assert type(a) is list and len(a)==len(e),path
  for i,(x,y) in enumerate(zip(a,e,strict=True)):exact(x,y,path+'/'+str(i))
 elif path.rsplit('/',1)[-1] in NUMERIC and type(e) in (int,float):
  assert type(a) in (int,float) and struct.pack('>d',float(a))==struct.pack('>d',float(e)),path
  comparisons+=1;negative_zero+=struct.pack('>d',float(e))==bytes.fromhex('8000000000000000')
 else:assert type(a) is type(e) and a==e,path
membership=loads((B/'ordinary-membership-before.json').read_bytes());recipes=loads((B/'aircx-recipes454-before.json').read_bytes())['cases'];bykey={(r['conditionId'],r['caseId']):r for r in recipes}
assert len(bykey)==454
summaries={}
for engine in ('duckdb','postgres'):
 report=ROOT/'conformance/results'/('sql-'+engine+'.json');value=loads(report.read_bytes());expected=membership['engines'][engine]
 rows=value['results'];assert value['language']=='sql' and value['engine']==engine and value['corpusDigest']==membership['corpusDigest']
 keys=[(r['ruleId'],r['caseId']) for r in rows];target={(r['ruleId'],r['caseId']) for r in expected['cases']}
 assert len(keys)==len(set(keys))==len(target) and set(keys)==target
 assert {r['ruleId'] for r in rows}==set(expected['ruleIds'])
 assert all(r['level']==2 and r['pass'] is True and r['differences']==[] for r in rows)
 raw=Path(str(report)+'.aircx-first.jsonl');seen=set()
 with raw.open() as f:
  header=loads(next(f));assert header['installedArtifact']['artifact']['phase']=='production'
  for line in f:
   row=loads(line);key=(row['ruleId'],row['caseId']);assert key in bykey and key not in seen;seen.add(key);recipe=bykey[key]
   request=bytes.fromhex(row['requestHex']);assert sha(request)==recipe['requestSha256'] and request==Path(recipe['request']).read_bytes()
   assert row['exit']==0 and row['argv'][row['argv'].index('--condition')+1]==key[0] and row['argv'][row['argv'].index('--backend')+1]==engine
   body=bytes.fromhex(row['stdoutHex']);expected_bytes=Path(recipe['expected']).read_bytes();assert sha(expected_bytes)==recipe['expectedSha256']
   exact(loads(body),loads(expected_bytes))
 assert seen==set(bykey)
 # Existing installed families retain separate ordinary/full sidecars, not a C6 projection.
 others={}
 for family,count in [('apar',351),('vpacc',73)]:
  p=Path(str(report)+'.'+family+'-first.jsonl')
  with p.open() as f:
   next(f);records=[loads(line) for line in f]
  assert len(records)==count and len({(r['ruleId'],r['caseId']) for r in records})==count
  assert all(r['exit'] in (0,2) and bytes.fromhex(r['stdoutHex']) for r in records)
  others[family]=count
 summaries[engine]=dict(ruleCount=len(expected['ruleIds']),caseCount=len(rows),aircxFullBodies=len(seen),otherInstalledFamilyFirstBodies=others,reportSha256=sha(report.read_bytes()),aircxRawSha256=sha(raw.read_bytes()))
with (B/'saved-ordinary-verification-first.json').open('x') as f:json.dump(dict(source=membership['source'],corpusDigest=membership['corpusDigest'],engines=summaries,aircxBinary64Comparisons=comparisons,negativeZeroExpectedWitnesses=negative_zero,scope='Full C6 bodies compared to frozen independent hand; other installed sidecars counted here, report passes independently checked; detailed historical family proofs remain separate',verifierSha256=sha(Path(__file__).read_bytes())),f,indent=2)
print('Saved ordinary reports/full908 AIRCx bodies PASS',comparisons,'binary64 checks')
