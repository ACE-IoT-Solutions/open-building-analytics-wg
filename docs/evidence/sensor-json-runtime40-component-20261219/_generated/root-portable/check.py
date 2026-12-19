from pathlib import Path,PurePosixPath
import hashlib,json,os,stat,sys,tarfile
proposal=Path('/tmp/oba-json40-portable-final2-proposal-20261219');out=Path('/tmp/oba-json40-portable-root-review-20261219');seen_docs={};resolved={};archives={};current_pins={}
def digest(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def safe(name):
 p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts and str(p)==name,name
 return name
def triple(v):return (v['sha256'],v['bytes'],v['mode'])
def load(info):
 identity=info['manifestSha256']
 if identity in seen_docs:return identity
 assert digest(info['manifestPath'])==identity and digest(info['path'])==info['archiveSha256']
 doc=json.loads(Path(info['manifestPath']).read_bytes());seen_docs[identity]=doc;archives[identity]=info
 for child in doc.get('externalArchives',{}).values():load(child)
 return identity
def get(identity,label,chain=()):
 key=(identity,label)
 if key in resolved:return resolved[key]
 assert key not in chain,key
 doc=seen_docs[identity]
 if 'logicalFiles' in doc:
  row=doc['logicalFiles'][label];storage=row['storage']
  if 'external' in storage:
   child=doc['externalArchives'][storage['external']];answer=get(child['manifestSha256'],storage['member'],chain+(key,));assert triple(answer[2])==triple(row)
  else:
   member=storage.get('member',storage.get('object'));assert member is not None;physical=doc['physicalFiles'][member];assert (physical['sha256'],physical['bytes'])==(row['sha256'],row['bytes']);answer=(identity,safe(member),row)
 else:
  rows=doc.get('members',doc.get('files'));row=rows[label];answer=(identity,safe(label),row)
 resolved[key]=answer;return answer
mpath=proposal/'MANIFEST.json';identity=digest(mpath);assert identity=='8de4f01c33be42b44161e52a242327141213fd7a918a99004531bb131b530c1a'
m=json.loads(mpath.read_bytes());seen_docs[identity]=m
for a in m['externalArchives'].values():load(a)
for name,row in m['physicalFiles'].items():
 safe(name);p=Path(row['sourcePath']);assert (digest(p),p.stat().st_size,stat.S_IMODE(p.stat().st_mode))==triple(row);current_pins[str(p)]=triple(row)
for name,row in m['logicalFiles'].items():
 safe(name);p=Path(row['sourcePath']);assert (digest(p),p.stat().st_size,stat.S_IMODE(p.stat().st_mode))==triple(row);assert (os.readlink(p) if p.is_symlink() else None)==row['sourceSymlink'];get(identity,name)
if '--streamed' in sys.argv:
 archives[identity]={'path':str(proposal/'proof.tar.gz'),'manifestPath':str(mpath),'archiveSha256':digest(proposal/'proof.tar.gz'),'manifestSha256':identity}
 for mid,info in archives.items():
  doc=seen_docs[mid];members=doc.get('physicalFiles',doc.get('members',doc.get('files')));seen=set()
  with tarfile.open(info['path'],'r|gz') as archive:
   for item in archive:
    safe(item.name);assert item.name not in seen;seen.add(item.name)
    if item.name=='MANIFEST.json':assert archive.extractfile(item).read()==Path(info['manifestPath']).read_bytes();continue
    row=members[item.name];assert item.mode==row['mode'];h=hashlib.sha256();size=0
    if item.issym():assert item.linkname==row['target'];body=item.linkname.encode();h.update(body);size=len(body)
    else:
     assert item.isfile();stream=archive.extractfile(item)
     for body in iter(lambda:stream.read(1048576),b''):h.update(body);size+=len(body)
    assert h.hexdigest()==row['sha256'] and size==row['bytes'],(mid,item.name)
  assert seen==set(members)|{'MANIFEST.json'},(mid,len(seen),len(members))
receipt={'state':'FULL_STREAM_AND_CURRENT_LOGICAL_CLOSURE_PASS' if '--streamed' in sys.argv else 'CURRENT_PROPOSAL_AND_RECURSIVE_REFERENCE_PREREVIEW_PASS','logical':len(m['logicalFiles']),'physical':len(m['physicalFiles']),'externalRefs':sum('external' in r['storage'] for r in m['logicalFiles'].values()),'authenticatedExternalArchives':len(archives)-(1 if '--streamed' in sys.argv else 0),'resolvedReferences':len(resolved),'currentPhysicalPins':len(current_pins),'calls':0,'extractions':0}
if '--streamed' in sys.argv:receipt.update(archiveSHA256=digest(proposal/'proof.tar.gz'),archiveBytes=(proposal/'proof.tar.gz').stat().st_size)
(out/('stream-receipt.json' if '--streamed' in sys.argv else 'prereview-receipt.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
