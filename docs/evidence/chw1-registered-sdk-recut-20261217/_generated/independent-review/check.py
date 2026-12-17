import hashlib,json,tarfile,zipfile
from pathlib import Path
r=Path('/tmp/oba-oa1-contract-draft-20261216')
p=Path('/tmp/oba-chw1-registered-sdk-unavailable-20261217')
out=Path('/tmp/oba-chw-registered-independent-review-20261217')
def sha(b):return hashlib.sha256(b).hexdigest()
base=r/'packages/python/src/open_building_analytics/chilled_water/source/_generated'
contract=json.loads((base/'contract.json').read_bytes());index=json.loads((base/'authority-index.json').read_bytes())
assert sha((base/'contract.json').read_bytes())=='cc8382881f8f270c70946750e8664050e45a3321518cf370a1b59003586807f3'
assert sha((base/'authority-index.json').read_bytes())==contract['authorityIndexSha256']
assert len(index['files'])==len({f['path'] for f in index['files']})==933
assert not set(contract['mutableQualificationFiles']) & {f['path'] for f in index['files']}
for f in index['files']:assert sha((r/f['path']).read_bytes())==f['sha256'],f['path']
info=json.loads((p/'python-archive-inspection.json').read_text())
w=Path(info['wheel']['path']);s=Path(info['sdist']['path']);c=p/'artifacts/oba-rules-0.1.0.crate'
assert sha(w.read_bytes())==info['wheel']['sha256'];assert sha(s.read_bytes())==info['sdist']['sha256']
assert sha(c.read_bytes())=='7b3aa0d783d638256464021caab3df3462fc19d670dab35e5e78d2e23986d64a'
with zipfile.ZipFile(w) as z,tarfile.open(s) as st,tarfile.open(c) as ct:
 for f in index['files']:
  assert sha(z.read('open_building_analytics/chilled_water/bundle/'+f['path']))==f['sha256']
  assert sha(st.extractfile('open_building_analytics-0.1.0/bundled-chilled-water/'+f['path']).read())==f['sha256']
  assert sha(ct.extractfile('oba-rules-0.1.0/bundle/'+f['path']).read())==f['sha256']
 # The physical default package files retain the live unavailable postimages.
 for name in contract['mutableQualificationFiles']:
  assert z.read('open_building_analytics/chilled_water/bundle/'+name)==(r/name).read_bytes()
  assert ct.extractfile('oba-rules-0.1.0/bundle/'+name).read()==(r/name).read_bytes()
old=r/'docs/evidence/chw1-registered-sdk-recut-20261217/_generated/prototype-v3/python'
oldcontract=json.loads((old/'contract.json').read_bytes());assert contract['caseIds']==oldcontract['caseIds']
# Verify retained native scientific/helper authority exactly, except documented0.6 metadata.
oldindex=json.loads((old/'authority-index.json').read_bytes())
kept=0
for f in oldindex['files']:
 if not f['path'].startswith(('spec/chw-low-delta/v1/','rules/openfdd/chw-1/')) and f['path']!='spec/VERSION':
  assert sha((r/f['path']).read_bytes())==f['sha256'];kept+=1
receipt={'sourceHead':'4b4c0e16584c90049360194c6915fca8bbd6e9af','immutableFiles':933,'independentSourceAndThreeArchiveHashComparisons':3732,'unchangedPriorAuthorityFiles':kept,'defaultPhysicalPostimages':'unavailable','scienceExecuted':False,'sourceReview':'bounded clear','noPromotion':True}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
