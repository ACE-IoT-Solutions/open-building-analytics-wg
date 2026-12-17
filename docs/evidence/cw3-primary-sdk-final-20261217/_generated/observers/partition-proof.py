import hashlib,io,json,tarfile
from pathlib import Path
b=Path(__file__).parent;source=b.parent/'oba-cw3-current-sdk-final-20261217.tar.gz';out=b/'portable-parts';out.mkdir();parts=[];archive=None;rows={};count=0;total=0

def close():
 global archive,rows,count,total
 if archive is None:return
 raw=(json.dumps(rows,sort_keys=True,indent=2)+'\n').encode();info=tarfile.TarInfo(f'PARTITION-MANIFEST-{count:02}.json');info.size=len(raw);archive.addfile(info,io.BytesIO(raw));archive.close();p=out/f'part-{count:02}.tar.gz';assert p.stat().st_size<90*1024**2
 parts.append(dict(file=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),payloadMembers=len(rows),payloadBytes=total));archive=None
with tarfile.open(source) as master:
 for m in master:
  if m.name=='FINAL-PORTABLE-MANIFEST.json':continue
  if archive is None or total+m.size>70*1024**2:
   close();count+=1;archive=tarfile.open(out/f'part-{count:02}.tar.gz','w:gz');rows={};total=0
  raw=master.extractfile(m).read();rows[m.name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());archive.addfile(m,io.BytesIO(raw));total+=len(raw)
close()
r=dict(masterArchiveSha256=hashlib.sha256(source.read_bytes()).hexdigest(),parts=parts,payloadMembers=sum(x['payloadMembers'] for x in parts),payloadBytes=sum(x['payloadBytes'] for x in parts));assert r['payloadMembers']==40638 and r['payloadBytes']==670179683
(b/'portable-partitions.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
