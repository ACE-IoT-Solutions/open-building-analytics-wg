from pathlib import Path,PurePosixPath
import hashlib,json,tarfile,zipfile,collections
B=Path('/tmp/oba-utility-si-bounded-portable-first-20261218');Q=Path('/tmp/oba-utility-si-portable-recipe-20261218');R=Path(__file__).parent
j=lambda p:json.loads(p.read_bytes())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while chunk:=f.read(1048576):h.update(chunk)
 return h.hexdigest()
archive=B/'utility-si-private-bounded-proof.tar.gz';manifest=B/'MANIFEST.json'
assert sha(archive)=='81631e353a030dd8ce4811394bb247c025d0dc8d71617dcbfb52a1d4b672443b' and archive.stat().st_size==99619841
assert sha(manifest)=='32f894d8ab6c7fca2e304ae8dc5ba3007540a113bd28c518ece7249242f0b561'
m=j(manifest);assert len(m)==413 and sum(r['bytes'] for r in m.values())==353794118
seen=set();size=0;index=None
with tarfile.open(archive,'r|gz') as t:
 for member in t:
  name=member.name;p=PurePosixPath(name);assert member.isfile() and not p.is_absolute() and '..' not in p.parts and name not in seen
  seen.add(name);f=t.extractfile(member);h=hashlib.sha256();n=0;parts=[]
  while chunk:=f.read(1048576):
   h.update(chunk);n+=len(chunk)
   if name=='LOGICAL-INDEX.json':parts.append(chunk)
  if name=='MANIFEST.json':assert h.hexdigest()==sha(manifest) and n==manifest.stat().st_size
  else:
   wanted=m[name];assert (h.hexdigest(),n,member.mode)==(wanted['sha256'],wanted['bytes'],wanted['mode']),name;size+=n
   if name=='LOGICAL-INDEX.json':index=json.loads(b''.join(parts))
assert seen==set(m)|{'MANIFEST.json'} and size==353794118
assert index==j(Q/'LOGICAL-INDEX.json') and sha(Q/'LOGICAL-INDEX.json')=='0a99a2d462ce072826d6e88968ddb457534745edbaa2ceaa1816507995272231'
objects=j(Q/'objects.json');assert len(objects)==413
logical_sha=sha(Q/'LOGICAL-INDEX.json')
assert set(objects)=={k.rsplit('/',1)[-1] for k in m if k.startswith('objects/')}|{logical_sha}
for digest,row in objects.items():
 p=Path(row['source']);assert sha(p)==digest==row['sha256'] and p.stat().st_size==row['bytes']
 assert m['LOGICAL-INDEX.json' if digest==logical_sha else 'objects/sha256/'+digest]['sha256']==digest
members=index['members'];assert len(members)==74726
projections={};zips={};counts=collections.Counter()
for name,row in members.items():
 p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts and type(row['mode']) is int
 counts[row['kind']]+=1
 if row['kind']!='file':assert row['kind'] in ('directory','symlink-descriptor');continue
 payload=row['payload']
 if 'object' in payload:
  obj=m['objects/sha256/'+payload['object']];assert obj['sha256']==row['sha256'] and obj['bytes']==row['bytes']
 else:
  digest=payload['archiveObject'];entry=payload['member'];key=(digest,entry)
  if key not in projections:
   if digest not in zips:zips[digest]=zipfile.ZipFile(objects[digest]['source'])
   body=zips[digest].read(entry);projections[key]={'sha256':hashlib.sha256(body).hexdigest(),'bytes':len(body)}
  assert projections[key]=={k:row[k] for k in ('sha256','bytes')},name
for z in zips.values():z.close()
assert len(projections)==1805 and counts=={'file':53841,'directory':20881,'symlink-descriptor':4}
critical={
 'wholeNativeReturns':sum(name.startswith('actual/native/corrected1/') and name.endswith('/raw-return.json') for name in members),
 'allRawErrors':sum(name.endswith('/raw-error.json') for name in members),
 'completeMarkers':sum(name.endswith('/complete.json') for name in members)}
assert critical=={'wholeNativeReturns':14,'allRawErrors':20,'completeMarkers':2}
deps=j(Q/'dependency-references.json');assert len(deps['completePhysicalDependencyMap'])==10654 and deps['supplementPaths']==[]
assert any(row.get('sha256')==sha(Q/'dependency-references.json') for row in members.values())
indices={};refs=[]
for ref in deps['archives']:
 rec=ref['receipt'];p=Path(rec['archive']);expected=rec.get('sha256',rec.get('archiveSha256'));assert sha(p)==expected
 pin=p.parent/'MANIFEST.json';assert sha(pin)==ref['manifestSha256'];raw=j(pin);indices[ref['label']]=raw.get('members',raw)
 assert ref['requiredSeparately'] and ref['notNewScientificCredit']
 refs.append({'label':ref['label'],'archiveSha256':expected,'manifestSha256':ref['manifestSha256'],'separateDependencyOnly':True})
for name,row in deps['completePhysicalDependencyMap'].items():
 original=indices[row['preimage']['archive']][row['preimage']['member']]
 assert row['pin']=={k:original[k] for k in ('sha256','bytes','mode')},name
r={'scope':'Independent saved SI portable archive and logical/dependency preimage verification; no scientific calls','archiveSha256':sha(archive),'safeUniqueRegularArchiveMembers':414,'payloadObjectsIncludingLogicalIndex':413,'payloadBytes':size,'logicalEntries':len(members),'logicalKinds':dict(counts),'uniqueZipProjections':len(projections),'criticalRawMembers':critical,'sourceObjectsRehashed':413,'dependencyPinsMapped':10654,'separateArchivesRehashed':refs,'transportRegularFileModesVerified':True,'logicalOriginalModesRecordedSeparately':True,'canonicalAdmission':False}
(R/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
