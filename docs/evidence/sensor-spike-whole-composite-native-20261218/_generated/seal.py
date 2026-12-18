"""Saved-only composite proof packing; no imports/calls to native or Source."""
from pathlib import Path
import hashlib,io,json,stat,tarfile,gzip,os
ROOT=Path('/tmp/oba-oa1-contract-draft-20261216')
OUT=Path(__file__).resolve().parent
members={}
def add(path,name,pin=None):
    path=Path(path);assert path.is_file(),str(path)
    raw=path.read_bytes();sha=hashlib.sha256(raw).hexdigest();mode=stat.S_IMODE(path.stat().st_mode)
    if pin is not None:assert (sha,len(raw),mode)==(pin['sha256'],pin['bytes'],pin['mode']),(str(path),pin)
    assert name not in members,name
    members[name]={'sourcePath':str(path),'sha256':sha,'bytes':len(raw),'mode':mode, 'sourceSymlink': {'target':os.readlink(path),'resolved':str(path.resolve())} if path.is_symlink() else None}
def tree(path,name):
    for p in sorted(Path(path).rglob('*')):
        if p.is_file():add(p,name+'/'+p.relative_to(path).as_posix())
current=Path('/tmp/oba-sensor-spike-affected3-verification-precall-20261218/lib-check')
old=Path('/tmp/oba-sensor-spike-whole26-verification-precall-20261218/lib-check')
source=json.loads((current/'source-inputs.json').read_bytes())
for row in source['files']:add(ROOT/row['path'],'source-current/'+row['path'],row)
prior=json.loads((old/'source-inputs.json').read_bytes());curr={r['path']:r for r in source['files']};oldmap=[]
for row in prior['files']:
    if row==curr[row['path']]:logical='source-current/'+row['path']
    else:
        path=Path('/tmp/oba-sensor-spike-affected3-source-precall-20261218/source9280-beforeimages')/Path(row['path']).name
        logical='source9280-preimages/'+Path(row['path']).name;add(path,logical,row)
    oldmap.append({'originalSourcePath':row['path'],'archivePath':logical,'sha256':row['sha256'],'bytes':row['bytes'],'mode':row['mode']})
for package in json.loads((current/'dependency-inputs.json').read_bytes())['packages']:
    for row in package['members']:add(Path(package['root'])/row['path'],'dependencies/'+package['name']+'-'+package['version']+'/'+row['path'],row)
runtime=json.loads((current/'runtime-inputs.json').read_bytes())
for row in runtime['files']:add(row['path'],'runtime/files/'+row['path'].lstrip('/'),row)
for directory,group in runtime['directories'].items():
    for row in group['files']:add(Path(directory)/row['path'],'runtime/directories/'+directory.lstrip('/')+'/'+row['path'],row)
for name,row in runtime['optionalConfiguration'].items():
    if row is not None:add(name,'runtime/config/'+name.lstrip('/'),row)
for row in json.loads((current/'independent-inputs.json').read_bytes())['files']:add(row['path'],'independent/'+row['path'].lstrip('/'),row)
paths=[
('compiler9280','/tmp/oba-sensor-spike-whole26-verification-precall-20261218'),
('native9280-original-unexecuted','/tmp/oba-sensor-spike-whole26-native-tests-precall-20261218'),
('native9280-first101','/tmp/oba-sensor-spike-whole26-native-tests-headroom1-precall-20261218'),
('compilered4','/tmp/oba-sensor-spike-affected3-verification-precall-20261218'),
('nativeed4-first0','/tmp/oba-sensor-spike-affected3-native-tests-precall-20261218'),
('source-projection','/tmp/oba-spike26-caller-descriptor-source-precall-20261218'),
('source-affected3','/tmp/oba-sensor-spike-affected3-source-precall-20261218'),
('failure-author-review','/tmp/oba-spike26-first-failure-author-review-20261218'),
('fresh-author-review','/tmp/oba-spike3-author-saved-review-20261218'),
('parent/compiler9280','/tmp/oba-spike26-compiler-parent-prereview-20261218'),
('parent/native9280','/tmp/oba-spike26-native-parent-prereview-20261218'),
('parent/compilered4','/tmp/oba-spike3-compiler-parent-prereview-20261218'),
('parent/nativeed4','/tmp/oba-spike3-native-parent-prereview-20261218'),
('parent/composite26','/tmp/oba-spike-composite26-parent-saved-review-20261218')]
for name,path in paths:tree(Path(path),name)
oldbinary=Path('/tmp/oba-sensor-spike-whole26-native-tests-headroom1-precall-20261218/artifact/spike26-test-binary')
assert hashlib.sha256(oldbinary.read_bytes()).hexdigest()=='01604fdd6c8f8631a89da9c88b79cc04ec0ba61e930dfd0b20dee5605ec4c4ec'
lineage={'scope':'23 source9280 accepted saved envelopes plus3 sourceed4 accepted;27 physicalcasecalls includes failedNY;26unique/composite only','oldSourceReconstruction':oldmap,'oldEmittedOriginalPath':'/tmp/oba-sensor-rust-compile-target-20261218/debug/deps/oba_rules-71a4358ac5f6b2cf','oldEmittedCurrentState':'OVERWRITTEN by fresh compile; NOT claimed unchanged now','oldBytesAuthenticatedPreservedCopy':str(oldbinary),'oldSha256':'01604fdd6c8f8631a89da9c88b79cc04ec0ba61e930dfd0b20dee5605ec4c4ec','freshSha256':'aa44116edb0871f5866c9c2d4d0bddb5e9f92328aa2783b050a87a399026c092','limits':'No Source replay/public/full-current-artifact26 or broadprovider/nullable/domain qualification; original96+fresh12raw; originalfailure retained; no Git context duplicated','nativeCallsDuringSeal':0}
(OUT/'LINEAGE.json').write_text(json.dumps(lineage,indent=2)+'\n')
add(OUT/'LINEAGE.json','LINEAGE.json');add(Path(__file__),'seal.py');add(OUT/'seal-first.py','seal-first.py');add(OUT/'seal-setup-first.json','seal-setup-first.json')
manifest={'format':'saved-composite-proof-v1','files':members,'payloadMembers':len(members),'payloadBytes':sum(r['bytes'] for r in members.values())}
raw=(json.dumps(manifest,indent=2)+'\n').encode();(OUT/'MANIFEST.json').write_bytes(raw)
with (OUT/'proof.tar.gz').open('xb') as sink:
    with gzip.GzipFile(fileobj=sink,mode='wb',mtime=0) as gz:
        with tarfile.open(fileobj=gz,mode='w|') as tar:
            for name,row in sorted(members.items()):
                data=Path(row['sourcePath']).read_bytes();assert hashlib.sha256(data).hexdigest()==row['sha256']
                info=tarfile.TarInfo(name);info.size=len(data);info.mode=row['mode'];tar.addfile(info,io.BytesIO(data))
            info=tarfile.TarInfo('MANIFEST.json');info.size=len(raw);info.mode=0o644;tar.addfile(info,io.BytesIO(raw))
archive=OUT/'proof.tar.gz';receipt={'payloadMembers':len(members),'payloadBytes':manifest['payloadBytes'],'archiveBytes':archive.stat().st_size,'archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'manifestSha256':hashlib.sha256(raw).hexdigest(),'scope':lineage['scope']}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
