from pathlib import Path
import tarfile,json,hashlib
root=Path(__file__).parent
quality=Path('/tmp/oba-vpacc-r-owned-codec-package-20261216/portable')
def members(path):
 with tarfile.open(path,'r:gz') as archive:
  return {m.name:archive.extractfile(m).read() for m in archive if m.isfile()}
def without_packaged(raw):return b'\n'.join(x for x in raw.splitlines() if not x.startswith(b'Packaged:'))
results=[]
for arm in ['current','previous']:
 old=members(quality/(arm+'-first-package.tar.gz'));new=members(root/(arm+'-first-package.tar.gz'))
 assert old.keys()==new.keys()
 changes=[]
 for name in old:
  if old[name]==new[name]:continue
  if name.endswith('/DESCRIPTION'):
   assert without_packaged(old[name])==without_packaged(new[name]);continue
  changes.append(name)
 assert len(changes)==4 and all('/inst/cards/vpacc.' in x or x.endswith('/inst/source-manifest.json') for x in changes),changes
 for name in changes:
  if '/inst/cards/' not in name:continue
  a=json.loads(old[name]);b=json.loads(new[name]);before=a['implementations']['r'].copy();after=b['implementations']['r'].copy()
  assert before.pop('status')=='not_implemented' and before.pop('path') is None
  assert after.pop('status')=='implemented' and after.pop('path')=='packages/r/R/vpacc-api.R'
  assert before==after
  a['implementations']['r']=None;b['implementations']['r']=None;assert a==b
 results.append({'arm':arm,'members':len(new),'onlyChangedMembers':changes,'allRuntimeBytesExactToQualifiedNim':True})
a=members(root/'current-first-package.tar.gz');b=members(root/'previous-first-package.tar.gz')
assert a.keys()==b.keys()
assert all(a[n]==b[n] or n.endswith('/DESCRIPTION') and without_packaged(a[n])==without_packaged(b[n]) for n in a)
base=json.loads((root/'baseline-nim-manifest.json').read_bytes())['files'];post=json.loads((root/'physical-postsync-manifest.json').read_bytes())['files']
assert base.keys()==post.keys() and len(base)==15542
changes=[n for n in base if base[n]!=post[n]]
assert len(changes)==7
for n,r in post.items():
 p=root/'source'/n;raw=p.read_bytes();assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256']
with (root/'package-closure-verification.json').open('x') as out:json.dump({'status':'PASS','results':results,'crossRuntimePackageDifferences':'DESCRIPTION Packaged only','fullSourceFiles':len(post),'sourceOnlyChanges':changes},out,indent=2);out.write('\n')
print('Package/runtime/physical seven-file/full-source closure PASS')
