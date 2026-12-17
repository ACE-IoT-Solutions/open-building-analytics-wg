from pathlib import Path
import tarfile,json,hashlib
root=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def members(p):
 with tarfile.open(p,'r:gz') as archive:return {m.name:archive.extractfile(m).read() for m in archive if m.isfile()}
a=members(root/'corrected/current-first-package.tar.gz');b=members(root/'corrected/previous-first-package.tar.gz')
assert a.keys()==b.keys()
changes=[]
for name in a:
 if a[name]==b[name]:continue
 assert name.endswith('/DESCRIPTION')
 strip=lambda raw:b'\n'.join(line for line in raw.splitlines() if not line.startswith(b'Packaged:'))
 assert strip(a[name])==strip(b[name]);changes.append(name)
qualified=json.loads((root/'generated-source-manifest.json').read_bytes())
assert len(qualified['functions'])==257
old=json.loads(Path('/tmp/oba-vpacc-r-owned-codec-package-20261216/portable/generated-source/packages/r/inst/source-manifest.json').read_bytes())
assert qualified['functions']==old['functions']
protected='9dd056d77773926c3b6e7d15df0db9a22792a35c4cad65282559b754bf993a07'
for p in ['rules/openfdd/oa-1/card.yaml','packages/r/inst/cards/openfdd.oa-1.json']:
 assert sha((root/'source-corrected'/p).read_bytes())==protected
assert sha(a['openbuildinganalytics/inst/cards/openfdd.oa-1.json'])==protected
assert a['openbuildinganalytics/inst/source-manifest.json']==(root/'generated-source-manifest.json').read_bytes()
for arm in ['current','previous']:
 folder=root/'corrected'/arm
 assert json.loads((folder/'installed-gates-first.json').read_bytes())['exit']==0
 assert json.loads((folder/'lint-first.json').read_bytes())['exit']==0
 assert '[ FAIL 0 | WARN 0 | SKIP 0 | PASS 1440 ]' in (folder/'full-tests-first.stdout').read_text()
 assert 'Status: OK' in (root/'corrected'/(arm+'-00check-first.log')).read_text()
with (root/'saved-package-verification.json').open('x') as out:
 json.dump({'status':'PASS','source':'4fa9eee5','packageMembers':len(a),'crossRuntimeDifferences':changes,'functionHashes257EqualPriorQualifiedRuntime':True,'protectedOaPairSha256':protected,'qualityPerArm':{'expectations':1440,'fail':0,'warn':0,'skip':0,'check':'Status: OK','lint':'PASS'},'packageSha256':{arm:sha((root/'corrected'/(arm+'-first-package.tar.gz')).read_bytes()) for arm in ['current','previous']}},out,indent=2);out.write('\n')
print('Actual package cross-runtime/257-function/OA/quality saved closure PASS')
