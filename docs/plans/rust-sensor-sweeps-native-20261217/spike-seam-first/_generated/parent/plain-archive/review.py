from pathlib import Path,PurePosixPath
import hashlib,json,tarfile
jobs=[('oba-sensor-spike-seam-native-portable-20261218','proof.tar.gz','604cfa7fc78db4217307c19b71183d3ba32da49ec6689d74f7bd16aed093ea83','f764ce9b33d832118791896a743c86bd5b4939847a0a6510078bc7d6f4eda4f7',7806,184573091,'')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
receipts=[]
for folder,name,archive_sha,manifest_sha,count,total,prefix in jobs:
 b=Path('/tmp')/folder;archive=b/name;manifest=b/'MANIFEST.json'
 assert sha(archive)==archive_sha and sha(manifest)==manifest_sha
 index=json.loads(manifest.read_bytes());rows=index['members'] if prefix=='' else index
 seen=set();size=0
 with tarfile.open(archive,'r|gz') as t:
  for m in t:
   p=PurePosixPath(m.name);assert not p.is_absolute() and '..' not in p.parts and m.isfile() and m.name not in seen
   seen.add(m.name);h=hashlib.sha256();n=0;f=t.extractfile(m)
   while True:
    chunk=f.read(1048576)
    if not chunk:break
    h.update(chunk);n+=len(chunk)
   if m.name=='MANIFEST.json':assert h.hexdigest()==manifest_sha and n==manifest.stat().st_size
   else:
    assert m.name.startswith(prefix);r=rows[m.name[len(prefix):]]
    assert (h.hexdigest(),n,m.mode)==(r['sha256'],r['bytes'],r['mode']),m.name;size+=n
 assert seen=={prefix+k for k in rows}|{'MANIFEST.json'} and len(rows)==count and size==total
 receipts.append({'archive':str(archive),'archiveSha256':archive_sha,'payloadFiles':count,'payloadBytes':total,'fullStreamSafeUniqueRegularHashSizeMode':True})
Path('/tmp/oba-spike-seam-plain-parent-archive-review-20261218/receipt.json').write_text(json.dumps({'scope':'Saved-only archive verification; no scientific calls','archives':receipts},indent=2)+'\n');print(json.dumps(receipts))
