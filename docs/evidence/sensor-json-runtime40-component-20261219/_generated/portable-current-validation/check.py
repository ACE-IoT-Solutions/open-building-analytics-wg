from pathlib import Path,PurePosixPath
import json,hashlib,stat
R=Path('/tmp/oba-json40-portable-final2-proposal-20261219')
O=Path('/tmp/oba-json40-portable-final2-validation-20261219')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(p.read_bytes())
m=load(R/'MANIFEST.json');bases={}
for k,a in m['externalArchives'].items():
 assert sha(Path(a['path']))==a['archiveSha256'] and sha(Path(a['manifestPath']))==a['manifestSha256']
 bases[k]=load(Path(a['manifestPath']))
for k,x in m['physicalFiles'].items():
 assert not PurePosixPath(k).is_absolute() and '..' not in PurePosixPath(k).parts
 p=Path(x['sourcePath']);assert sha(p)==x['sha256'] and p.stat().st_size==x['bytes'] and stat.S_IMODE(p.stat().st_mode)==x['mode']
for k,x in m['logicalFiles'].items():
 assert not PurePosixPath(k).is_absolute() and '..' not in PurePosixPath(k).parts
 s=x['storage']
 if 'external' in s:
  b=bases[s['external']];row=b.get('logicalFiles',b.get('members'))[s['member']]
 else:row=m['physicalFiles'][s['member']]
 assert (row['sha256'],row['bytes'],row['mode'])==(x['sha256'],x['bytes'],x['mode'])
 p=Path(x['sourcePath'])
 if x['sourceSymlink'] is not None:assert p.is_symlink() and str(p.readlink())==x['sourceSymlink']
assert not (R/'proof.tar.gz').exists()
receipt={'state':'CLOSED_PROPOSAL_PHYSICAL_AND_REFERENCE_VALIDATION_PASS_NO_ARCHIVE_STREAMED','manifestSha256':sha(R/'MANIFEST.json'),'physicalPayloads':len(m['physicalFiles']),'logicalFiles':len(m['logicalFiles']),'externalReferences':sum('external' in x['storage'] for x in m['logicalFiles'].values()),'physicalBytes':sum(x['bytes'] for x in m['physicalFiles'].values()),'allPhysicalCurrent':True,'allExternalArchivesAndManifestsCurrent':True,'allReferenceHashSizeModeMatch':True,'sourceSymlinkProvenanceExact':True,'calls':0}
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
