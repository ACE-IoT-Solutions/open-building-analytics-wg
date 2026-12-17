"""Independent saved DEFAULT source/artifact audit, no runtime execution."""
from pathlib import Path
import hashlib,json,subprocess,zipfile
P=Path('/tmp/oba-apar-axon-default-current-first-20261217');S=P/'source';R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');O=Path(__file__).parent;HEAD='140fb2ce8cf627c36282aa4404be119e1e1e76c4'
sha=lambda b:hashlib.sha256(b).hexdigest();read=lambda p:json.loads(p.read_bytes())
before=read(P/'source-before.json');paths=sorted(before);assert len(paths)==16278
raw=subprocess.check_output(['git','cat-file','--batch'],input=''.join(HEAD+':'+p+'\n'for p in paths).encode(),cwd=R);pos=0;changed=[]
for p in paths:
 end=raw.index(b'\n',pos);header=raw[pos:end].split();assert header[1]==b'blob';n=int(header[2]);pos=end+1;body=raw[pos:pos+n];pos+=n+1
 assert sha(body)==before[p]['sha256']and n==before[p]['bytes']
 current=(S/p).read_bytes()
 if current!=body:changed.append(p)
assert pos==len(raw)and changed==['packages/axon/src/xeto/aceiot.oba/funcs.xeto']
package=S/'packages/axon';art=read(P/'actual-build-artifacts.json')
for p,row in art.items():b=(package/p).read_bytes();assert sha(b)==row['sha256']and len(b)==row['bytes']
w=read(package/'build/library-witness.json');assert len(w['sources'])==128
for p,pin in w['sources'].items():assert sha((package/p).read_bytes())==pin
lib=package/'lib/xeto/aceiot.oba.xetolib';assert sha(lib.read_bytes())==w['librarySha256']=='68d09df5f2141c9458da2d1a62449edafa61705345c718ea3c0d29f6a1d6ffdc'
with zipfile.ZipFile(lib)as z:
 names=z.namelist();assert len(names)==len(set(names))and all(not Path(n).is_absolute()and'..'not in Path(n).parts for n in names)
 for p in ['meta.xeto','lib.xeto','funcs.xeto']:assert z.read(p)==(package/'src/xeto/aceiot.oba'/p).read_bytes()
image=read(package/'build/runtime/image-witness.json');assert w['image']==image;assert image['imageId']=='477cbdb3f5a5f5fb64e59c4b536040c89f2c014272fb5507f838347d685a292a'
h=hashlib.sha256()
for p in ['container/Containerfile','container/runtime.json','container/build.py','container/cache.py']:h.update(p.encode()+b'\0'+(package/p).read_bytes()+b'\0')
assert h.hexdigest()==image['inputsDigest']=='261f29af8c7cc5707dc4f33e47b39d26da8d7baced6ab479d7dc0f1f1c96f025'
for n in range(1,29):
 card=read(S/f'rules/apar/r{n:02d}/card.yaml');entry=card['implementations']['axon'];assert entry['status']=='implemented'and entry['path']=='packages/axon/native/apar/api.axon'
 receipt=read(P/'guards-first/default-receipt.json')
assert len(receipt['ruleDefaults'])==28 and receipt['explicitCodecEmptyChecks']==2 and receipt['nativeConfigBeforeMissingCSV']is True
out={'result':'bounded SOURCE/ARTIFACT CLEAR','currentRootReport':'HOLD distinct source file-set/funcs mismatch; do not restamp','sourceHead':HEAD,'sourcePreimagesExactGit':16278,'postPreparationChanges':changed,'overlays':False,'compiledLibrarySha256':sha(lib.read_bytes()),'librarySourcePins':128,'image':image,'guards':'28 actual defaults/2 codecs/config-before-CSV','productionMetadata':'all28 default APARAxon admitted; copied exactGit no capability overlays'}
(O/'source-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
