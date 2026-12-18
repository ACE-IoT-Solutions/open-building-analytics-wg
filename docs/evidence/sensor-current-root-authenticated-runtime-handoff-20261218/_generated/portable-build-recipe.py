"""Archive already-used bytes only; no package imports, evaluator or replay."""
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import tarfile

OUT = Path('/tmp/oba-current-root-authenticated-runtime-portable-first-20261218')
PRIMARY = Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg')
roots = {
 'original-construction': '/tmp/oba-current-root-source-runtime-first-20261218',
 'corrected-context': '/tmp/oba-current-root-source-runtime-metadata-corrected1-first-20261218',
 'normal-actual': '/tmp/oba-current-root-authenticated-consumers-first-20261218',
 'profiles-actual': '/tmp/oba-current-root-authenticated-profiles-origin-fixed-first-20261218',
 'namespace-observation': '/tmp/oba-current-root-namespace-origins-first-20261218',
 'authenticated-wheel-acquisition': '/tmp/oba-sensor-source-runtime-wheel-acquisition-first-20261218',
 'adoption-provenance': '/tmp/oba-sensor-source-runtime-adoption-provenance-first-20261218',
 'python-runtime': '/Users/acedrew/.local/share/uv/python/cpython-3.13.14-macos-aarch64-none',
 'normal-author-saved-postchecks': '/tmp/oba-current-root-normal-saved-postchecks-first-20261218',
}
for name in ['sensor-current-root-runtime-qualification-precall-20261218','sensor-current-root-metadata-context-corrected1-precall-20261218','sensor-current-root-metadata-preflight2-precall-20261218','sensor-current-root-consumer-precall-20261218','sensor-current-root-namespace-origin-precall-20261218','sensor-source-runtime-wheel-provenance-20261218']:
 roots['source-packets/'+name] = str(PRIMARY/'docs/evidence'/name)
for name in [
 'oba-current-root-source-runtime-manufacture-outer-first-20261218',
 'oba-current-root-source-runtime-preflight-outer-first-20261218',
 'oba-current-root-source-runtime-corrected1-context-outer-first-20261218',
 'oba-current-root-source-runtime-corrected1-preflight-outer-first-20261218',
 'oba-current-root-source-runtime-preflight2-outer-first-20261218',
 'oba-current-root-authenticated-consumer-normal-outer-first-20261218',
 'oba-current-root-origin-fixed-namespace-outer-first-20261218',
 *['oba-current-root-origin-fixed-'+x+'-outer-first-20261218' for x in ['szvav','oa1','chw1','cw3']],
]: roots['outer/'+name] = '/tmp/'+name
for name in [
 'oba-current-root-manufacture-parent-precall-20261218',
 'oba-current-root-manufacture-parent-review-20261218',
 'oba-current-root-preflight-preservation-source-review-20261218',
 'oba-current-root-corrected-context-parent-source-review-20261218',
 'oba-current-root-metadata-preflight2-parent-review-20261218',
 'oba-current-root-consumer-parent-prereview-20261218',
 'oba-current-root-normal-saved-parent-review-20261218',
 'oba-namespace-origin-parent-prereview-20261218',
 'oba-current-root-profile-saved-parent-review-20261218',
 'oba-source-wheel-parent-review-20261218',
]: roots['parent-reviews/'+name] = '/tmp/'+name
members = {}; omitted = []
def add(name, source):
 assert name not in members and not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts
 mode=source.lstat().st_mode & 0o777
 if source.is_symlink():
  target=os.readlink(source); resolved=posixpath.normpath(posixpath.join(posixpath.dirname(name),target))
  assert not PurePosixPath(target).is_absolute() and not resolved.startswith('../')
  members[name]={'kind':'symlink','mode':mode,'linkTarget':target,'linkTargetSha256':hashlib.sha256(target.encode()).hexdigest(),'source':str(source)}
 else:
  assert source.is_file(),str(source)
  raw=source.read_bytes();members[name]={'kind':'file','mode':mode,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'source':str(source)}
for prefix, root in roots.items():
 root=Path(root);assert root.is_dir(),str(root)
 for directory, dirs, files in os.walk(root,followlinks=False):
  base=Path(directory)
  for name in list(dirs):
   path=base/name; rel=path.relative_to(root).as_posix()
   if prefix=='original-construction' and rel in {'uv-cache','tmp'}:
    dirs.remove(name);omitted.append({'path':str(path),'reason':'task-local installer cache/temporary storage; no source/artifact/actual retained there'})
   elif path.is_symlink():
    dirs.remove(name);add(prefix+'/'+rel,path)
  for name in files:
   path=base/name;add(prefix+'/'+path.relative_to(root).as_posix(),path)
 print(json.dumps({'indexedRoot':prefix,'members':len(members)}),flush=True)
# Retain every exact declared observer input, including the used uv executable.
plan=json.loads((PRIMARY/'docs/evidence/sensor-current-root-namespace-origin-precall-20261218/_generated/plan.json').read_bytes())
for name,expected in plan['inputs'].items():
 source=Path(name);raw=source.read_bytes();assert len(raw)==expected['bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256']
 add('declared-observer-inputs/'+hashlib.sha256(name.encode()).hexdigest()[:20]+'/'+source.name,source)
add('proof-build-recipe.py',Path(__file__))
for name,row in members.items():
 if row['kind']=='symlink':
  resolved=posixpath.normpath(posixpath.join(posixpath.dirname(name),row['linkTarget']))
  assert resolved in members and members[resolved]['kind']=='file',(name,resolved)
manifest={'scope':'CURRENT_CODE_AUTHENTICATED_RUNTIME_SCOPED_QUALIFICATION_NOT_DEPENDENCY_ADOPTION','members':members,'omittedDisposableDirectories':omitted,'originalNormalExit':1,'normalSavedAcceptedComparisons':3405,'originalNormalNamespaceSearchLocations':'NOT_OBSERVED','separateNamespaceMetadataExit':0,'freshProfileCases':441,'profileExits':[0,0,0,0]}
manifest_raw=(json.dumps(manifest,indent=2)+'\n').encode();(OUT/'MANIFEST.json').write_bytes(manifest_raw)
archive=OUT/'current-code-authenticated-runtime-proof.tar.gz'
with archive.open('xb') as file:
 with gzip.GzipFile(fileobj=file,mode='wb',mtime=0,compresslevel=6) as zipped:
  with tarfile.open(fileobj=zipped,mode='w|',format=tarfile.PAX_FORMAT) as tar:
   for name,row in members.items():
    info=tarfile.TarInfo(name);info.mode=row['mode'];info.mtime=0
    if row['kind']=='symlink':
     assert os.readlink(row['source'])==row['linkTarget'];info.type=tarfile.SYMTYPE;info.linkname=row['linkTarget'];tar.addfile(info)
    else:
     raw=Path(row['source']).read_bytes();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],name
     info.size=len(raw);tar.addfile(info,io.BytesIO(raw))
   info=tarfile.TarInfo('MANIFEST.json');info.mode=0o644;info.size=len(manifest_raw);info.mtime=0;tar.addfile(info,io.BytesIO(manifest_raw))
print(json.dumps({'archiveCreated':str(archive)}),flush=True)
# Independent stream read of every payload and exact embedded manifest.
seen=set();payload_count=0;regular_bytes=0;links=0
with tarfile.open(archive,'r|gz') as tar:
 for member in tar:
  name=member.name;assert name not in seen and not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts;seen.add(name)
  if name=='MANIFEST.json':assert member.isfile() and tar.extractfile(member).read()==manifest_raw;continue
  row=members[name];assert member.mode==row['mode']
  if row['kind']=='file':
   assert member.isfile() and member.size==row['bytes'];raw=tar.extractfile(member).read();assert hashlib.sha256(raw).hexdigest()==row['sha256'];regular_bytes+=len(raw)
  else:assert member.issym() and member.linkname==row['linkTarget'];links+=1
  payload_count+=1
assert seen==set(members)|{'MANIFEST.json'}
raw=archive.read_bytes();receipt={'archive':str(archive),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'payloadMembers':payload_count,'regularPayloadBytes':regular_bytes,'safeInternalSymlinks':links,'manifestSha256':hashlib.sha256(manifest_raw).hexdigest(),'allMembersStreamReread':True,'embeddedManifestExact':True,'sourceOrScientificExecution':False,'normalOriginalExit':1,'separateNamespaceAndFourProfilesExit0':True}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
