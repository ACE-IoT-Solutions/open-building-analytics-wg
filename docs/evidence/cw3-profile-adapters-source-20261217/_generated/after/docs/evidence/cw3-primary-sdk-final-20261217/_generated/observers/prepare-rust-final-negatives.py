import hashlib,json,tarfile
from pathlib import Path
b=Path(__file__).parent;archive=next((b/'positive-rust-final-dist').glob('*.crate'));rows=[]
for kind in ('bad-card','bad-profile','missing-authority','stale-authority'):
 root=b/'rust-final-negatives'/kind;root.mkdir(parents=True)
 with tarfile.open(archive) as t:t.extractall(root,filter='data')
 src=root/'oba-rules-0.1.0';contract=json.loads((src/'src/condenser_water/source/_generated/contract.json').read_bytes());profile=contract['profileId'];mp=contract['qualifiedMembership']['path'];manifest=json.loads((src/'bundle'/mp).read_bytes());resource=manifest['cases'][0]['expected']['path'];relative=contract['cardPaths'][0] if kind=='bad-card' else mp if kind=='bad-profile' else resource
 p=src/'bundle'/relative;old=p.read_bytes()
 if kind in ('bad-card','bad-profile'):
  value=json.loads(old)
  if kind=='bad-card':value['implementations']['rust']['profiles'][profile]['path']='packages/rust/not-the-entrypoint.rs'
  else:value['availability']='metadata_only'
  raw=(json.dumps(value,indent=2,ensure_ascii=True,allow_nan=False)+'\n').encode();p.write_bytes(raw)
  path=src/'bundle/manifest.json';data=json.loads(path.read_bytes());matched=[r for r in data['files'] if r['source']==relative];assert len(matched)==1;matched[0]['sha256']=hashlib.sha256(raw).hexdigest();path.write_text(json.dumps(data,separators=(',',':'))+'\n')
 elif kind=='stale-authority':raw=old+b' ';p.write_bytes(raw)
 else:raw=None;p.unlink()
 rows.append(dict(variant=kind,path=relative,before=hashlib.sha256(old).hexdigest(),after=None if raw is None else hashlib.sha256(raw).hexdigest(),mutableInventoryUpdated=kind in ('bad-card','bad-profile')))
(b/'rust-final-negatives/overlays.json').write_text(json.dumps(rows,indent=2)+'\n')
