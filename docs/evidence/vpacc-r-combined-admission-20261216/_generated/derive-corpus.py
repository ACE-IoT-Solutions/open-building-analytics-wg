"""Independent source-only corpus freeze before report invocation, no evaluator imports."""
from pathlib import Path
import hashlib,json
root=Path(__file__).parent
source=root/'source-corrected'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Reproduce the documented corpus definition from files, independently of R output.
paths=set()
def files(folder):
 return [p for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
paths.update(files(source/'spec'))
for card in (source/'rules').rglob('card.yaml'):
 paths.add(card)
 for folder in ('vectors','native-vectors'):paths.update(files(card.parent/folder))
for name in ('provenance.py','results.schema.json','aircx.py','economizer.py','reset_trim.py','vpacc.py','schedule_runtime.py'):
 p=source/'conformance'/name
 if p.exists():paths.add(p)
inventory=source/'conformance/schedule_runtime_authority.json'
assert sha(inventory)=='8b7ac80b6180bd2283f142be5d03fb661dbf3ad1fa49b326064b0e23b2f628be'
paths.add(inventory)
for name,digest in json.loads(inventory.read_bytes()).items():
 p=source/name;assert sha(p)==digest;paths.add(p)
for name in ('vpacc-rich-hand-contracts','vpacc-rich-supplement'):
 paths.update(p for p in files(source/'docs/evidence'/name/'_generated') if p.suffix=='.json')
for p in files(source/'packages/r'):
 if p.suffix in ('.py','.sql','.rs','.R','.r','.axon','.fan','.xeto','.mo','.cxf','.toml') and not set(p.relative_to(source).parts)&{'target','node_modules','__pycache__','.venv','build','dist','.Rcheck','pkg','data'}:paths.add(p)
p=source/'packages/r/inst/openfdd-profile/bindings.json'
if p.exists():paths.add(p)
for helper,inv,expected,nested in [
 ('unitary_fcu.py','unitary_fcu_authority.json','2f0c339cdeffc85b758475bd1b5a07261be2b2fc437fdda0cb97b1b6aa5a5384',True),
 ('unitary_fcu_scoped.py','unitary_fcu_scoped_authority.json','d93cd84d5a21b72d97c71ebbd767ad3cbed9c40e9c3100cbaada39623a459e01',False)]:
 p=source/'conformance'/helper
 if not p.exists():continue
 paths.add(p);p=source/'conformance/_generated'/inv;assert sha(p)==expected;paths.add(p)
 pins=json.loads(p.read_bytes());pins=pins['pins'] if nested else pins
 for name,digest in pins.items():p=source/name;assert sha(p)==digest;paths.add(p)
h=hashlib.sha256()
for p in sorted(paths,key=lambda p:p.relative_to(source).parts):
 h.update(str(p.relative_to(source)).encode()+b'\0'+p.read_bytes()+b'\0')
corpus=h.hexdigest()
ledger=source/'docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json'
assert sha(ledger)=='5c6189965d2cb86e7c61ff8304162913b16689ea290239c5e73bc5100c967650'
identities=[]
for row in json.loads(ledger.read_bytes()):
 case=json.loads((source/row['sourceCase']).read_bytes())
 assert sha(source/row['richExpected'])==row['richExpectedSha256']
 identities.append([case['vpaccBinding']['channel'],case['id']])
assert len(identities)==len({tuple(x) for x in identities})==73

expected=json.loads((root/'expected-identities.json').read_bytes())
assert len(expected['nativeIds'])==62 and len(expected['identities'])==1842
with (root/'independent-corpus-before-reports.json').open('x') as out:
 json.dump({'source':'4fa9eee5','scope':'Source-only before actual reports, no evaluator imports','corpusDigest':corpus,'corpusFiles':len(paths),'expectedIdentitiesSha256':sha(root/'expected-identities.json')},out,indent=2);out.write('\n')
print(corpus,len(paths),'files;1842 independently frozen identities')
