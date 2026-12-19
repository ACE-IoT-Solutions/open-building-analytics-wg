"""Metadata-only proposal builder. No observer/Source imports or target calls."""
from pathlib import Path
import hashlib,json,os,stat
ROOT=Path(__file__).resolve().parent
PACK=Path('/tmp/oba-sensor-json-runtime-observer-traceback1-final1-precall-20261219')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(p.read_bytes())
def write(p,x):
 with p.open('x') as f:f.write(json.dumps(x,indent=2)+'\n')
def main():
 assert not (ROOT/'MANIFEST.json').exists() and not (ROOT/'proof.tar.gz').exists()
 bases={
 'fingerprint24':{'path':'/tmp/oba-sensor-fingerprint24-portable-20261218/proof.tar.gz','archiveSha256':'ae107c048a692e7a2dc2ae70ea0cdf8e8f034c47dacfac59505bf1c5e3a07793','manifestPath':'/tmp/oba-sensor-fingerprint24-portable-20261218/MANIFEST.json','manifestSha256':'f9ffb8dacb3e0eec34d982f60efeb46ae8fc522c1ce9e41d700ef8316a81b2ad'},
 'original44':{'path':'/tmp/oba-openfdd-sensor-reference-portable-first-20261217/sensor-sweeps-original-reference.tar.gz','manifestPath':'/tmp/oba-openfdd-sensor-reference-portable-first-20261217/MANIFEST.json'}}
 index={}
 for key,b in bases.items():
  ah=sha(Path(b['path']));mh=sha(Path(b['manifestPath']))
  if 'archiveSha256' in b:assert ah==b['archiveSha256'] and mh==b['manifestSha256']
  else:b.update(archiveSha256=ah,manifestSha256=mh)
  doc=load(Path(b['manifestPath'])); entries=doc.get('logicalFiles',doc.get('members'))
  for name,p in entries.items():
   if p.get('type','regular')=='regular':index.setdefault((p['sha256'],p['bytes'],p['mode']),{'external':key,'member':name})
 physical={};logical={};links={}
 def add(name,path,pin=None):
  assert name not in logical,name
  path=Path(path);rawsha=sha(path);size=path.stat().st_size;mode=stat.S_IMODE(path.stat().st_mode)
  if pin:assert (rawsha,size,mode)==(pin['sha256'],pin['bytes'],pin['mode']),(name,str(path))
  key=(rawsha,size,mode)
  if key in index:storage=index[key]
  else:
   member=f'objects/{rawsha}-{mode:o}'
   physical.setdefault(member,{'sourcePath':str(path),'sha256':rawsha,'bytes':size,'mode':mode})
   storage={'member':member}
  logical[name]={'sourcePath':str(path),'sha256':rawsha,'bytes':size,'mode':mode,'sourceSymlink':os.readlink(path) if path.is_symlink() else None,'storage':storage}
 def tree(name,path):
  path=Path(path)
  for p in sorted(path.rglob('*')):
   if p.is_file():add(name+'/'+p.relative_to(path).as_posix(),p)
   elif p.is_symlink():links[name+'/'+p.relative_to(path).as_posix()]={'sourcePath':str(p),'target':os.readlink(p),'resolved':str(p.resolve())}
 for name,path in [
 ('packet',PACK),('predecessor','/tmp/oba-sensor-json-runtime-observer-precall-20261219'),('intermediate','/tmp/oba-sensor-json-runtime-observer-traceback1-precall-20261219'),
 ('source40-findings','/tmp/oba-sensor-json-runtime-source-precall-20261218'),('source40-peer','/tmp/oba-sensor-json-runtime-source-peer-20261219'),
 ('observer-peer','/tmp/oba-json40-observer-source-peer-20261219'),('root-prereview','/tmp/oba-json40-observer-root-prereview-20261219'),
 ('root-saved-review','/tmp/oba-json40-root-saved-review-20261219'),('prior-final1-proposal','/tmp/oba-json40-portable-final1-proposal-20261219'),('prior-openstdout-proposal','/tmp/oba-json40-portable-proposal-20261219'),('proposal-author-validation','/tmp/oba-json40-portable-proposal-validation-20261219'),
 ('terminal-metadata','/tmp/oba-json40-first-terminal-metadata-20261219'),('author-saved-review','/tmp/oba-json40-author-saved-review-20261219')]:tree(name,path)
 # All exact input paths in frozen snapshots, excluding historical archive bytes
 # already authenticated as explicit external archive dependencies.
 snapshots=load(PACK/'input-snapshots.json');paths={}
 def walk(x,base=None):
  if isinstance(x,dict):
   if 'root' in x:base=Path(x['root'])
   if {'path','sha256','bytes','mode'}<=set(x):
    p=Path(x['path']);p=p if p.is_absolute() else base/p
    if p.name!='proof.tar.gz':
     key=str(p);assert key not in paths or paths[key]==x;paths[key]=x
   for k,v in x.items():
    if k!='oldArchives':walk(v,base)
  elif isinstance(x,list):
   for y in x:walk(y,base)
 walk(snapshots)
 for i,(p,pin) in enumerate(sorted(paths.items())):add(f'frozen-inputs/{i:05}/{Path(p).name}',p,pin)
 for name in ('README-DRAFT.md','prepare.py','seal.py'):
  add('recipe/'+name,ROOT/name)
 m={'format':'deduplicated-saved-proof-v1','scope':'New prospective Source JSON40 component only:36conditional/3unexecuted/1capture-only. Original124 integer policy unobserved; no FDD/native/public qualification.','physicalFiles':physical,'logicalFiles':logical,'externalArchives':bases,'nonregularLinks':links,'requiresParentReviewBeforeStream':True}
 write(ROOT/'MANIFEST.json',m)
 receipt={'status':'CLOSED_METADATA_PROPOSAL_PENDING_PARENT_REVIEW_NO_ARCHIVE_YET','manifestSha256':sha(ROOT/'MANIFEST.json'),'physicalPayloads':len(physical),'physicalBytes':sum(x['bytes'] for x in physical.values()),'logicalFiles':len(logical),'externalRefs':sum('external' in x['storage'] for x in logical.values()),'frozenDistinctInputPaths':len(paths),'source52Unchanged':True,'sourceRuntimeCopies':0,'targetCalls':0,'streamCommand':['/Users/acedrew/.local/share/uv/python/cpython-3.13.14-macos-aarch64-none/bin/python3.13','-I','-S','-B',str(ROOT/'seal.py'),'--parent-reviewed-manifest-sha256',sha(ROOT/'MANIFEST.json')]}
 write(ROOT/'proposal-receipt.json',receipt);print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
