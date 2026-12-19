"""Verify saved proof physical stream and logical/external refs, no extraction."""
from pathlib import Path,PurePosixPath
import json,hashlib,tarfile
ROOT=Path(__file__).resolve().parent
raw=(ROOT/'MANIFEST.json').read_bytes();m=json.loads(raw);seen=set();total=0
with tarfile.open(ROOT/'proof.tar.gz','r|gz') as archive:
    for member in archive:
        name=member.name;p=PurePosixPath(name)
        assert member.isfile() and not p.is_absolute() and '..' not in p.parts and name not in seen,name
        seen.add(name);h=hashlib.sha256();size=0;body=[]
        stream=archive.extractfile(member)
        while True:
            chunk=stream.read(1048576)
            if not chunk:break
            h.update(chunk);size+=len(chunk)
            if name=='MANIFEST.json':body.append(chunk)
        if name=='MANIFEST.json':assert b''.join(body)==raw
        else:
            pin=m['physicalFiles'][name];assert (size,h.hexdigest(),member.mode)==(pin['bytes'],pin['sha256'],pin['mode']),name;total+=size
assert seen==set(m['physicalFiles'])|{'MANIFEST.json'}
external={}
for key,ref in m['externalArchives'].items():
    data=Path(ref['manifestPath']).read_bytes();assert hashlib.sha256(data).hexdigest()==ref['manifestSha256']
    external[key]=json.loads(data)['files']
for name,row in m['logicalFiles'].items():
    p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts
    storage=row['storage']
    if 'object' in storage:
        data=m['physicalFiles'][storage['object']];assert (data['sha256'],data['bytes'])==(row['sha256'],row['bytes'])
    else:
        data=external[storage['external']][storage['member']]
        assert (data['sha256'],data['bytes'],data['mode'])==(row['sha256'],row['bytes'],row['mode'])
result={'physicalRegularMembers':len(seen),'physicalPayloadBytes':total,'logicalFiles':len(m['logicalFiles']),
 'allPhysicalSafeUniqueSizeModeSha':True,'allLogicalAndExternalByteModeRefsValid':True,'embeddedManifestExact':True,
 'externalWholeArchive':'previously independently fullstream-reviewed; current sha confirmed during seal, not re-extracted',
 'extraction':False,'nativeSourceCalls':0}
(ROOT/'stream-review.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
