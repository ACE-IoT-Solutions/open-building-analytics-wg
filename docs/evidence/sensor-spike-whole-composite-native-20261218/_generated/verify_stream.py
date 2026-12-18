"""Saved-only stream verification; never extracts or imports payload."""
from pathlib import Path,PurePosixPath
import tarfile,json,hashlib
ROOT=Path(__file__).resolve().parent
raw=(ROOT/'MANIFEST.json').read_bytes();manifest=json.loads(raw);expected=manifest['files'];seen=set();total=0
with tarfile.open(ROOT/'proof.tar.gz','r|gz') as archive:
    for member in archive:
        name=member.name;p=PurePosixPath(name)
        assert member.isfile() and not p.is_absolute() and '..' not in p.parts and name not in seen,name
        seen.add(name);stream=archive.extractfile(member);digest=hashlib.sha256();size=0;body=[]
        while True:
            chunk=stream.read(1024*1024)
            if not chunk:break
            digest.update(chunk);size+=len(chunk)
            if name=='MANIFEST.json':body.append(chunk)
        if name=='MANIFEST.json':assert b''.join(body)==raw
        else:
            pin=expected[name];assert (size,digest.hexdigest(),member.mode)==(pin['bytes'],pin['sha256'],pin['mode']),name
            total+=size
assert seen==set(expected)|{'MANIFEST.json'}
result={'regularMembers':len(seen),'payloadMembers':len(expected),'payloadBytes':total,'manifestSha256':hashlib.sha256(raw).hexdigest(),'allSafeUniqueRegularSizeModeSha':True,'embeddedManifestExact':True,'extracted':False,'nativeCalls':0}
(ROOT/'stream-review.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
