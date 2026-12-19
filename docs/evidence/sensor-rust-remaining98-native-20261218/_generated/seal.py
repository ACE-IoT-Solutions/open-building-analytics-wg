"""Saved-only content-deduplicated proof, with authenticated external byte refs."""
from pathlib import Path
import json,hashlib,stat,os,io,tarfile,gzip,subprocess
OUT=Path(__file__).resolve().parent
ROOT=Path('/tmp/oba-oa1-contract-draft-20261216')
PRIOR=Path('/tmp/oba-sensor-spike-composite26-portable-20261218')
CURRENT=Path('/tmp/oba-sensor-remaining98-testcompile-corrected1-precall-20261218/test-no-run')
NATIVE=Path('/tmp/oba-sensor-remaining98-native-tests-precall-20261218')
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576),b''):h.update(chunk)
    return h.hexdigest()
prior_raw=(PRIOR/'MANIFEST.json').read_bytes()
assert hashlib.sha256(prior_raw).hexdigest()=='e6b5f47f1df0c0a2f1fef9c28e891e8a332d7420acba687db74c731fe461722e'
assert sha(PRIOR/'proof.tar.gz')=='8f1ff27ef5c86c8f8c4b0d60cf47585335a6a48a14e0e662d3e92a9fc8c1ef6c'
prior=json.loads(prior_raw);external={}
for name,row in sorted(prior['files'].items()):external.setdefault((row['sha256'],row['bytes'],row['mode']),name)
logical={};objects={}
def add(path,name,pin=None):
    path=Path(path);assert path.is_file(),str(path)
    raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest();mode=stat.S_IMODE(path.stat().st_mode)
    if pin:assert (digest,len(raw),mode)==(pin['sha256'],pin['bytes'],pin['mode']),str(path)
    row={'sourcePath':str(path),'sha256':digest,'bytes':len(raw),'mode':mode,
         'sourceSymlink':{'target':os.readlink(path),'resolved':str(path.resolve())} if path.is_symlink() else None}
    if (digest,len(raw),mode) in external:
        row['storage']={'external':'spike-composite26','member':external[(digest,len(raw),mode)]}
    else:
        object_name='objects/'+digest
        row['storage']={'object':object_name}
        objects.setdefault(object_name,{'sha256':digest,'bytes':len(raw),'mode':0o444,'sourcePath':str(path)})
    if name in logical:assert logical[name]==row,name
    else:logical[name]=row

def tree(path,prefix):
    for q in sorted(Path(path).rglob('*')):
        if q.is_file():add(q,prefix+'/'+q.relative_to(path).as_posix())
source=json.loads((CURRENT/'source-inputs.json').read_bytes())
for row in source['files']:add(ROOT/row['path'],'source92/'+row['path'],row)
old=json.loads(Path('/tmp/oba-sensor-remaining98-verification-precall-20261218/lib-check/source-inputs.json').read_bytes())
source_by={r['path']:r for r in source['files']};epoch7=[]
for row in old['files']:
    if row==source_by[row['path']]:name='source92/'+row['path']
    else:
        assert row['path'].endswith('/parameter_controls.rs')
        name='source7ec/parameter_controls.rs'
        add('/tmp/oba-sensor98-test-fixture-repair-source-20261218/before.rs',name,row)
    epoch7.append({'path':row['path'],'logicalPath':name,'sha256':row['sha256'],'bytes':row['bytes'],'mode':row['mode']})
# Original8f was not an emitted whole98 binary. Preserve its authenticated Git
# source view with exact unchanged physical data and bounded Git beforeimages.
epoch8=[]
for row in source['files']:
    path=row['path']
    if path.endswith('/remaining_whole_controls.rs'):continue
    if path in {'packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/'+n for n in ('mod.rs','spike_whole_controls.rs','parameter_controls.rs')}:
        raw=subprocess.check_output(['git','show','8f4bef903:'+path],cwd=ROOT)
        before=OUT/'git-beforeimages-corrected1'/Path(path).name;before.parent.mkdir(exist_ok=True)
        before.write_bytes(raw);before.chmod(0o644);name='source8f-beforeimages/'+Path(path).name
        add(before,name)
    else:name='source92/'+path
    epoch8.append({'path':path,'logicalPath':name,'sha256':logical[name]['sha256'],'bytes':logical[name]['bytes'],'mode':logical[name]['mode']})
deps=json.loads((CURRENT/'dependency-inputs.json').read_bytes())
for pkg in deps['packages']:
    for row in pkg['members']:add(Path(pkg['root'])/row['path'],'dependencies/'+pkg['name']+'-'+pkg['version']+'/'+row['path'],row)
runtime=json.loads((CURRENT/'runtime-inputs.json').read_bytes())
for row in runtime['files']:add(row['path'],'runtime/files/'+row['path'].lstrip('/'),row)
for directory,data in runtime['directories'].items():
    for row in data['files']:add(Path(directory)/row['path'],'runtime/directories/'+directory.lstrip('/')+'/'+row['path'],row)
for path,row in runtime['optionalConfiguration'].items():
    if row is not None:add(path,'runtime/config/'+path.lstrip('/'),row)
for row in json.loads((CURRENT/'independent-inputs.json').read_bytes())['files']:
    add(row['path'],'independent/'+row['path'].lstrip('/'),row)
paths=[
('compiler-first','/tmp/oba-sensor-remaining98-verification-precall-20261218'),
('compiler-corrected','/tmp/oba-sensor-remaining98-testcompile-corrected1-precall-20261218'),
('native98',str(NATIVE)),('fixture-repair','/tmp/oba-sensor98-test-fixture-repair-source-20261218'),
('author-saved','/tmp/oba-sensor98-author-saved-review-20261218'),
('parent-source-peer','/tmp/oba-rust-sensor-remaining98-source-peer-20261218'),
('parent-compiler','/tmp/oba-sensor98-compiler-parent-prereview-20261218'),
('parent-corrected','/tmp/oba-sensor98-corrected-test-parent-prereview-20261218'),
('parent-native','/tmp/oba-sensor98-native-parent-prereview-20261218'),
('parent-saved','/tmp/oba-sensor98-parent-saved-review-20261218')]
for name,path in paths:tree(path,name)
# Pin original scientific/code branch witnesses referenced by the new source map.
for row in json.loads((ROOT/'docs/plans/rust-sensor-sweeps-native-20261217/remaining98-source/_generated/source-pins.json').read_bytes())['files']:
    add(row['path'],'original-source/'+Path(row['path']).name)
tree(ROOT/'docs/plans/rust-sensor-sweeps-native-20261217/timestamp-precall','timestamp-authority')
add('/tmp/oba-spike-composite26-parent-archive-review-20261218/receipt.json','external-prior-parent-review.json')
lineage={'scope':'native98 one invocation,95completeRuleResult envelopes +3exact original SourceRefusals within98; no fullsingleartifact124/public/widerdomain credit',
 'epochs':{'8f':'reviewed production source view, no whole98 emitted binary claimed','7ec':'observer/source first library0 then preserved testcompile101','92dc':'two test-only fixture expects; correctedtestcompile0/native98 FIRST0'},
 'source7ec':epoch7,'source8f':epoch8,
 'SPIKEprior':'23old+3new composite is EXTERNAL immutable prior proof, not replayed/restamped',
 'oldEmittedTarget':'overwritten; old01604fdd/aa44116e bytes remain authenticated prior execution copies, not current target',
 'protectedCW':'all3 inventories/guards retained; unrelated unique CW contents stay preserved in owned WT, not duplicated here',
 'nativeReplay':False}
(OUT/'LINEAGE.json').write_text(json.dumps(lineage,indent=2)+'\n')
add(OUT/'LINEAGE.json','LINEAGE.json');add(Path(__file__),'seal.py');add(OUT/'verify_stream.py','verify_stream.py');add(OUT/'seal-first.py','seal-first.py');add(OUT/'verify_stream-first.py','verify_stream-first.py');add(OUT/'seal-setup-first.json','seal-setup-first.json')
external_rows=sum('external' in row['storage'] for row in logical.values())
manifest={'format':'deduplicated-saved-proof-v1','physicalFiles':objects,'logicalFiles':logical,
 'externalArchives':{'spike-composite26':{'path':str(PRIOR/'proof.tar.gz'),'archiveSha256':'8f1ff27ef5c86c8f8c4b0d60cf47585335a6a48a14e0e662d3e92a9fc8c1ef6c','manifestPath':str(PRIOR/'MANIFEST.json'),'manifestSha256':hashlib.sha256(prior_raw).hexdigest(),'parentReceiptLogicalPath':'external-prior-parent-review.json'}},
 'scope':lineage['scope']}
raw=(json.dumps(manifest,indent=2)+'\n').encode();(OUT/'MANIFEST.json').write_bytes(raw)
with (OUT/'proof.tar.gz').open('xb') as sink:
    with gzip.GzipFile(fileobj=sink,mode='wb',mtime=0) as gz:
        with tarfile.open(fileobj=gz,mode='w|') as tar:
            for name,row in sorted(objects.items()):
                data=Path(row['sourcePath']).read_bytes();assert hashlib.sha256(data).hexdigest()==row['sha256']
                info=tarfile.TarInfo(name);info.size=len(data);info.mode=row['mode'];tar.addfile(info,io.BytesIO(data))
            info=tarfile.TarInfo('MANIFEST.json');info.size=len(raw);info.mode=0o644;tar.addfile(info,io.BytesIO(raw))
receipt={'archiveSha256':sha(OUT/'proof.tar.gz'),'archiveBytes':(OUT/'proof.tar.gz').stat().st_size,
 'manifestSha256':hashlib.sha256(raw).hexdigest(),'physicalPayloads':len(objects),'physicalPayloadBytes':sum(r['bytes'] for r in objects.values()),
 'logicalFiles':len(logical),'externalLogicalRefs':external_rows,'newStoredLogicalRefs':len(logical)-external_rows,
 'runtimeDuplication':'matching prior-authenticated bytes referenced, not repacked','scope':lineage['scope']}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
