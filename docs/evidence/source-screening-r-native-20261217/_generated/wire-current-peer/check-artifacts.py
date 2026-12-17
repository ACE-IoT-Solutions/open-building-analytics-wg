"""Saved package/schema/source custody only; never load R or evaluator."""
from pathlib import Path,PurePosixPath
import tarfile,json,hashlib
from jsonschema import Draft202012Validator
P=Path('/tmp/oba-r-s6-wire-current-proof-20261217')
O=Path('/tmp/oba-r-s6-wire-current-independent-review-20261217')
def sha(b):return hashlib.sha256(b).hexdigest()
schema=P/'positive-context/conformance/results.schema.json'
v=Draft202012Validator(json.loads(schema.read_bytes()))
for label in ['ahu','other']:
 r=json.loads((P/f'r-s6-wire-producer-first-{label}.json').read_bytes());v.validate(r)
artifacts={}
for mode in ['default','positive']:
 source=P/f'{mode}-context/packages/r'
 tar=P/f'r-s6-wire-{mode}-build/openbuildinganalytics_0.1.0.tar.gz'
 members={};r_sources=0;cards=0
 with tarfile.open(tar,'r:gz') as archive:
  for m in archive:
   name=PurePosixPath(m.name)
   assert not name.is_absolute() and '..' not in name.parts
   assert m.name not in members
   if m.isdir():continue
   assert m.isfile(),m.name
   body=archive.extractfile(m).read();assert len(body)==m.size
   members[m.name]={'bytes':len(body),'sha256':sha(body)}
   relative=name.relative_to('openbuildinganalytics')
   if len(relative.parts)>1 and relative.parts[0]=='R':
    assert body==(source/relative).read_bytes();r_sources+=1
   if relative.parts[:2]==('inst','cards'):
    assert body==(source/relative).read_bytes();cards+=1
   if relative.as_posix() in ['NAMESPACE','inst/source-manifest.json']:
    assert body==(source/relative).read_bytes()
 assert r_sources==len(list((source/'R').glob('*.R'))) and cards==118
 library=P/f'r-s6-wire-{mode}-library/openbuildinganalytics'
 bins={str(f.relative_to(library)):{'sha256':sha(f.read_bytes()),'bytes':f.stat().st_size} for f in library.rglob('*') if f.is_file() and f.suffix in ['.rdb','.rdx','.so']}
 assert bins
 artifacts[mode]={'tarSha256':sha(tar.read_bytes()),'tarBytes':tar.stat().st_size,'regularMembers':len(members),'exactRSourceFiles':r_sources,'exactCards':cards,'installedBinaryPins':bins}
result={'mode':'saved package/schema only','reportSchemas2':True,'schemaSha256':sha(schema.read_bytes()),'artifacts':artifacts,'limits':['No runtime namespace/library execution or installed dependency validation by reviewer.','Default Rcheck StatusOK read separately; private-positive has install/runtime proof, not a separately claimed Rcheck.']}
(O/'artifact-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS two report schemas, two safe source TARs/allRbytes118cards+manifest, actual installed binary pins')
