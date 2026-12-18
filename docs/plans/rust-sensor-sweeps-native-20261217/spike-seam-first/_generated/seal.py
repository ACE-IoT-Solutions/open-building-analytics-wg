"""Saved-data seal only; no compiler, binary, Source or evaluator calls."""
from pathlib import Path,PurePosixPath
import gzip,hashlib,json,os,shutil,stat,subprocess,tarfile
ROOT=Path('/tmp/oba-oa1-contract-draft-20261216')
OUT=Path('/tmp/oba-sensor-spike-seam-native-portable-20261218')
assert shutil.disk_usage(ROOT).free>=3*1024**3
OUT.mkdir();P=OUT/'payload';P.mkdir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy_file(src,dst,pin=None):
 assert src.is_file()and not src.is_symlink(),str(src)
 if pin:assert (sha(src),src.stat().st_size,stat.S_IMODE(src.stat().st_mode))==(pin['sha256'],pin['bytes'],pin['mode']),str(src)
 dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();shutil.copy2(src,dst)
 assert src.read_bytes()==dst.read_bytes()and stat.S_IMODE(src.stat().st_mode)==stat.S_IMODE(dst.stat().st_mode)
def copy_tree(src,dst):
 assert src.is_dir(),str(src)
 for p in sorted(src.rglob('*')):
  assert not p.is_symlink(),str(p)
  if p.is_file():copy_file(p,dst/p.relative_to(src))
C=Path('/tmp/oba-sensor-spike-seam-plain1-verification-precall-20261218')
N=Path('/tmp/oba-sensor-spike-seam-plain1-native-tests-precall-20261218')
F=Path('/tmp/oba-sensor-spike-seam-laboratory1-native-tests-precall-20261218')
assert json.loads((N/'first/spike-seam-twenty-seven/exit.json').read_bytes())=={'exitCode':0}
assert json.loads((F/'first/spike-seam-twenty-seven/exit.json').read_bytes())=={'exitCode':101}
assert json.loads((N/'saved-review-receipt.json').read_bytes())['cases']==27
for root in [N,F]:assert all(json.loads((root/'first/spike-seam-twenty-seven/post-custody.json').read_bytes()).values())
epochs={
 'initial-unexecuted':'/tmp/oba-sensor-spike-seam-verification-precall-20261218',
 'guard-failure1':'/tmp/oba-sensor-spike-seam-attribution1-verification-precall-20261218',
 'guard-failure2':'/tmp/oba-sensor-spike-seam-attribution2-verification-precall-20261218',
 'attribution3-compile':'/tmp/oba-sensor-spike-seam-attribution3-verification-precall-20261218',
 'attribution3-native-unexecuted':'/tmp/oba-sensor-spike-seam-native-tests-precall-20261218',
 'laboratory1-compile':'/tmp/oba-sensor-spike-seam-laboratory1-verification-precall-20261218',
 'laboratory1-native-first101':str(F),
 'plain1-compile':str(C),'plain1-native-first0':str(N),
}
for name,path in epochs.items():copy_tree(Path(path),P/'epochs'/name)
parents={
 'attribution3-compile':'/tmp/oba-spike-seam-corrected-compile-parent-prereview-20261218',
 'laboratory1-compile':'/tmp/oba-spike-seam-lab-compile-parent-prereview-20261218',
 'laboratory1-native':'/tmp/oba-spike-seam-lab-native-parent-prereview-20261218',
 'laboratory1-failure':'/tmp/oba-spike-seam-laboratory1-parent-failure-review-20261218',
 'plain1-compile':'/tmp/oba-spike-seam-plain-compile-parent-prereview-20261218',
 'plain1-native':'/tmp/oba-spike-seam-plain-native-parent-prereview-20261218',
 'plain1-saved':'/tmp/oba-spike-seam-plain-parent-saved-review-20261218',
}
for name,path in parents.items():copy_tree(Path(path),P/'parent-reviews'/name)
source=json.loads((N/'source-inputs.json').read_bytes())
for row in source['files']:copy_file(ROOT/row['path'],P/'source-current'/row['path'],row)
# Source contexts differ only in this test observer. Preserve exact Git blobs
# and a full path-to-body mapping for every frozen compiler source epoch.
actor='packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/spike_seam_controls.rs'
source_maps={}
for epoch in ['initial-unexecuted','attribution3-compile','laboratory1-compile','plain1-compile']:
 frozen=Path(epochs[epoch]);phase=frozen/'lib-check';launch=json.loads((phase/'launch-before.json').read_bytes());rows=json.loads((phase/'source-inputs.json').read_bytes())['files'];mapping={}
 for row in rows:
  current=P/'source-current'/row['path']
  if current.exists()and sha(current)==row['sha256']and current.stat().st_size==row['bytes']and stat.S_IMODE(current.stat().st_mode)==row['mode']:
   mapping[row['path']]=str(current.relative_to(P))
  else:
   assert row['path']==actor,(epoch,row['path'])
   body=subprocess.run(['git','show',launch['sourceHeadAtFreeze']+':'+actor],cwd=ROOT,check=True,capture_output=True).stdout
   assert hashlib.sha256(body).hexdigest()==row['sha256']and len(body)==row['bytes']
   variant=P/'source-variants'/(launch['sourceHeadAtFreeze']+'-spike_seam_controls.rs');variant.parent.mkdir(exist_ok=True)
   if not variant.exists():variant.write_bytes(body);variant.chmod(row['mode'])
   assert sha(variant)==row['sha256'];mapping[row['path']]=str(variant.relative_to(P))
 source_maps[epoch]={'head':launch['sourceHeadAtFreeze'],'files':mapping}
(P/'source-epochs.json').write_text(json.dumps(source_maps,indent=2)+'\n')
deps=json.loads((N/'dependency-inputs.json').read_bytes())
for pkg in deps['packages']:
 for row in pkg['members']:copy_file(Path(pkg['root'])/row['path'],P/'dependencies'/(pkg['name']+'-'+pkg['version'])/row['path'],row)
copy_tree(ROOT/'docs/plans/rust-sensor-sweeps-native-20261217/spike-seam-precall',P/'source-control-packet')
copy_file(Path(__file__),P/'seal.py')
(P/'README.md').write_text('''# Private integrated SPIKE seam27 portable proof

Preserves source-only findings, two disk-guard refusals, all three successful
compile-only epochs, an unused earlier compiled native packet, laboratory1
FIRST101 and corrected plain1 FIRST0. The failed epoch stopped at case9 frame
RawIndex(Shape) after eight projected seam passes; its25 raw records remain
unchanged. Actor-only plain/labels fixture translation fixes setup without
changing the original27 independent expected projections or production owners.
The two prefrozen float32/Boolean lab cases use explicit typed setup without
claiming public carrier reachability. Private Position attribution is not a
Source exception. Source variants and full compiler epoch mappings are retained.

Corrected ONE exact test passes27 original projected outcomes with121 complete
raw records, including original/translated carrier spec+bytes, frame/typed
column or absolute/gap Results, callback events, full returned trace, warnings,
proof alignment and atomic assignment/error. Raw actuals flush before checks.
All ten native before/after guards remain true. The author's saved checker
verifies projections, typed input preservation and trace joins; it does NOT
claim new independent full-trace goldens. Its first metadata-checker syntax
failure is preserved separately. Root's independent full saved review included.

Library379warnings and cfg(test) compilation67warnings/zeroerrors are explicit.
No listing, originalSource, oldcomponent or API124 calls occurred. Nullable
upstream diff/abs remains incomplete; prospective typed masked input does not
qualify it. WholeSPIKE, fullsensor/runner/public/package/admission remain open.
No original expected, scientific tolerance, card or live capabilities changed.

Full4542 current compiler source files and74 registry packages/3036 source files
are included once, plus exact source variants and actual owned compiled binary
copies for every preserved epoch. Compiler/SDK/system/protectedCW inputs are
INVENTORIED/REFERENCED, not copied as a wholeOS, SDK or unrelated CW proof.
Older independent component archives are referenced by existing source-control
docs and are not duplicated here. Only saved-data reads, metadata Git blob
retrieval, lossless copying/compression and independent stream verification
were used to seal this archive; no evaluators were replayed.
''')
rows={}
for p in sorted(P.rglob('*')):
 assert not p.is_symlink()
 if p.is_file():rows[p.relative_to(P).as_posix()]={'sha256':sha(p),'bytes':p.stat().st_size,'mode':stat.S_IMODE(p.stat().st_mode)}
manifest={'scope':'Private integrated SPIKE seam27 saved proof, failed+corrected epochs; no full sensor/public claim','members':rows}
raw=(json.dumps(manifest,indent=2)+'\n').encode();(P/'MANIFEST.json').write_bytes(raw);(OUT/'MANIFEST.json').write_bytes(raw)
archive=OUT/'proof.tar.gz'
with archive.open('xb')as stream:
 with gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0)as z:
  with tarfile.open(fileobj=z,mode='w')as tar:
   for name in sorted([*rows,'MANIFEST.json']):tar.add(P/name,arcname=name,recursive=False)
seen=set();total=0
with tarfile.open(archive,'r:gz')as tar:
 for m in tar:
  path=PurePosixPath(m.name);assert m.isfile()and not path.is_absolute()and'..'not in path.parts and m.name not in seen
  seen.add(m.name);b=tar.extractfile(m).read();total+=len(b)
  if m.name=='MANIFEST.json':assert b==raw
  else:
   want=rows[m.name];assert (hashlib.sha256(b).hexdigest(),len(b),m.mode)==(want['sha256'],want['bytes'],want['mode'])
assert seen==set(rows)|{'MANIFEST.json'}
receipt={'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'manifestSha256':sha(OUT/'MANIFEST.json'),'payloadMembers':len(rows),'safeUniqueRegularMembersIncludingManifest':len(seen),'payloadBytes':sum(v['bytes']for v in rows.values()),'expandedBytesIncludingManifest':total,'sourceFiles':len(source['files']),'dependencyPackages':len(deps['packages']),'dependencyFiles':sum(len(v['members'])for v in deps['packages']),'correctedNativeCases':27,'correctedRawRecords':121,'failedNativeRawRecords':25,'previousEpochPreserved':True,'status':'ALL_SIZE_MODE_SHA_SAFE_PATHS_VERIFIED','scope':'private seam only; no fullSPIKE/API124/nullable-upstream claim'}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
