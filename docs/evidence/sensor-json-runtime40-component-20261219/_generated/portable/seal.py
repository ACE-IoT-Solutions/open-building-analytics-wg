"""Direct-stream byte archive; run only after separate parent review of manifest."""
from pathlib import Path
import argparse,gzip,hashlib,io,json,stat,tarfile
ROOT=Path(__file__).resolve().parent

def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--parent-reviewed-manifest-sha256',required=True)
 args=parser.parse_args()
 mpath=ROOT/'MANIFEST.json'; raw=mpath.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==args.parent_reviewed_manifest_sha256
 m=json.loads(raw)
 for a in m['externalArchives'].values():
  assert digest(Path(a['path']))==a['archiveSha256']
  assert digest(Path(a['manifestPath']))==a['manifestSha256']
 for p in m['physicalFiles'].values():
  src=Path(p['sourcePath'])
  assert digest(src)==p['sha256'] and src.stat().st_size==p['bytes'] and stat.S_IMODE(src.stat().st_mode)==p['mode']
 target=ROOT/'proof.tar.gz'; assert not target.exists()
 with target.open('xb') as output:
  with gzip.GzipFile(filename='',mode='wb',fileobj=output,mtime=0) as gz:
   with tarfile.open(fileobj=gz,mode='w|') as tar:
    for name,p in sorted(m['physicalFiles'].items()):
     src=Path(p['sourcePath']); info=tarfile.TarInfo(name);info.size=p['bytes'];info.mode=p['mode'];info.mtime=0
     with src.open('rb') as stream:tar.addfile(info,stream)
     assert digest(src)==p['sha256']
    info=tarfile.TarInfo('MANIFEST.json');info.size=len(raw);info.mode=0o644;info.mtime=0
    tar.addfile(info,io.BytesIO(raw))
 result={'status':'BYTES_STREAMED_PENDING_INDEPENDENT_PARENT_ARCHIVE_REVIEW','archiveSha256':digest(target),'archiveBytes':target.stat().st_size,'manifestSha256':hashlib.sha256(raw).hexdigest(),'physicalPayloads':len(m['physicalFiles']),'logicalFiles':len(m['logicalFiles']),'externalReferences':sum('external' in x['storage'] for x in m['logicalFiles'].values()),'scientificCalls':0,'copiesOrExtractions':0}
 with (ROOT/'stream-receipt.json').open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
