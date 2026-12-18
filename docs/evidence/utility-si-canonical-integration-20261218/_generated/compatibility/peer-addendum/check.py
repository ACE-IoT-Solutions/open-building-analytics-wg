"""Independent static CHW authority / sync / exact-file-length metadata review."""
from pathlib import Path
from copy import deepcopy
import ast
import hashlib
import json
import subprocess

R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve()
P=Path(__file__).parent
B=Path('/tmp/oba-utility-si-chw-authority-recut-20261218').resolve()
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={}
def use(p):
 p=Path(p);assert p.is_file() and not p.is_symlink(),str(p)
 raw=p.read_bytes();pins[str(p)]={'sha256':sha(raw),'bytes':len(raw)};return raw

def git(name):return subprocess.check_output(['git','-C',str(R),'show','HEAD:'+name])
rr=Path('packages/rust/crates/oba-rules/src/chilled_water/source/_generated')
pp=Path('packages/python/src/open_building_analytics/chilled_water/source/_generated')
ib=use(B/'before'/rr/'authority-index.json');cb=use(B/'before'/rr/'contract.json')
ia=use(R/rr/'authority-index.json');ca=use(R/rr/'contract.json')
assert use(R/pp/'authority-index.json')==ia and use(R/pp/'contract.json')==ca
before=json.loads(ib);after=json.loads(ia);assert len(before['files'])==len(after['files'])==933
changes=[]
for b,a in zip(before['files'],after['files'],strict=True):
 assert b['path']==a['path']
 raw=use(R/a['path']);assert sha(raw)==a['sha256']
 if 'bytes' in a:assert a['bytes']==len(raw)
 if b!=a:
  assert a['path']=='spec/roles/oba-roles.json' and set(a)==set(b)=={'path','sha256'}
  assert b['sha256']=='0a0fae6aab0ea5f5449b881d82278afc5ec9dd8100ebb1fb316aece6a0df824f'
  assert a['sha256']=='0c9e5aefe3cad878087a08b7d325fee79379d4f01cdd1803a75233bc33a26f56'
  changes.append(a['path'])
assert changes==['spec/roles/oba-roles.json']
restored=deepcopy(after);restored['files']=before['files'];assert restored==before
oldc=json.loads(cb);newc=json.loads(ca);assert newc['authorityIndexSha256']==sha(ia)
newc['authorityIndexSha256']=oldc['authorityIndexSha256'];assert oldc==newc
assert sha(ca)=='aa74e93952d0f1b48ce6e8878969ba12fd30f2d3cc7152fa9f5ee713a4e7d130'
assert sha(ia)=='397851e63d7377f85a4674e356f25a064f7a7d98d6bf6d6a1bfb283c82328eea'
for name in ['scripts/chilled_water/authority_v6.py','packages/python/src/open_building_analytics/chilled_water/gate.py','packages/rust/crates/oba-rules/src/chilled_water/gate.rs']:
 b=use(B/'before'/name);a=use(R/name)
 expected=b.replace(sha(cb).encode(),sha(ca).encode())
 if name.endswith('authority_v6.py'):expected=expected.replace(sha(ib).encode(),sha(ia).encode())
 assert a==expected,name
# Fourth CW sync consumer and CHW pin change only the two exact manifest bindings.
name='scripts/sync_rust_package.py';b=git(name);a=use(R/name)
expected=b.replace(b'c3f5ce7c1bfb777da6b827af810cb35abbb01646890b6f2615f02ac8c52c4330',b'a66119a0073c972b0e2b905291a6629fe82edf1cb2fd2635b86530f7e4f7564f')
expected=expected.replace(sha(cb).encode(),sha(ca).encode());assert a==expected
# Saved first intermediate differs solely by the mistakenly added roles bytes field.
mi=use(B/'intermediate-first'/rr/'authority-index.json');mc=use(B/'intermediate-first'/rr/'contract.json')
intermediate=deepcopy(after);next(v for v in intermediate['files'] if v['path']=='spec/roles/oba-roles.json')['bytes']=(R/'spec/roles/oba-roles.json').stat().st_size
assert json.loads(mi)==intermediate
assert json.loads(mc)=={**oldc,'authorityIndexSha256':sha(mi)}
for name in ['recut.py','correct-saved-metadata.py','receipt.json']:use(B/name)
# Exemptions remain exact whole-byte hashes; no authored-source/length policy change.
name='scripts/check_file_length.py';old_tree=ast.parse(git(name));new_tree=ast.parse(use(R/name))
def extract(tree):
 assignments=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CW_METADATA' for t in n.targets)]
 assert len(assignments)==1
 value=ast.literal_eval(assignments[0].value);tree.body.remove(assignments[0]);return value,ast.dump(tree,include_attributes=False)
old_map,old_ast=extract(old_tree);new_map,new_ast=extract(new_tree);assert old_ast==new_ast and set(old_map)==set(new_map)=={'spec/roles/oba-roles.json','spec/rule-card.schema.json'}
for name,digest in new_map.items():assert sha(use(R/name))==digest
receipt={'verdict':'BOUNDED_SOURCE_METADATA_CLEAR','CHWAuthorityRows':933,'changedRows':changes,'unchangedRows':932,'contractOnlyIndexHashChanged':True,'mirrorsByteExact':True,'CWFourthSyncConsumer':'Exact new CW hash only, plus independently checked CHW hash recut','fileLengthExemptions':'Same two keys, exact current hashes; all executable AST other than those values unchanged','firstIntermediatePreserved':'Only erroneous roles bytes key and matching index hash; corrected to original row schema','sourceImportsSDKBuildRuntimeScientificCalls':0,'newInstalledQualificationClaimed':False,'pins':pins}
(P/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('SOURCE/METADATA CLEAR: CHW933 one-row inverse; fourth CW sync and file-length exact-hash policy unchanged')
