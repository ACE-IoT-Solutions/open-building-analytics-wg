import hashlib,json,subprocess
from pathlib import Path
base=Path(__file__).parent
src=base/'positive-source'
c=json.loads((src/'packages/python/src/open_building_analytics/condenser_water/source/_generated/contract.json').read_bytes())
p=c['qualifiedMembership']['path'];profile=c['profileId']
manifest=json.loads((src/p).read_bytes());bad=manifest['cases'][0]['expected']['path']
ledger=[]
for kind in ('bad-card','bad-profile','missing-authority','stale-authority'):
    dest=base/'negative-python'/kind/'source';dest.parent.mkdir(parents=True)
    subprocess.run(['cp','-cR',str(src),str(dest)],check=True)
    relative=c['cardPaths'][0] if kind=='bad-card' else p if kind=='bad-profile' else bad
    target=dest/relative;old=target.read_bytes()
    if kind in ('bad-card','bad-profile'):
        value=json.loads(old)
        if kind=='bad-card':value['implementations']['python']['profiles'][profile]['path']='packages/python/not-the-entrypoint.py'
        else:value['availability']='metadata_only'
        raw=(json.dumps(value,indent=2,ensure_ascii=True,allow_nan=False)+'\n').encode();target.write_bytes(raw)
    elif kind=='stale-authority':raw=old+b' ';target.write_bytes(raw)
    else:raw=None;target.unlink()
    ledger.append(dict(kind=kind,path=relative,before=hashlib.sha256(old).hexdigest(),after=None if raw is None else hashlib.sha256(raw).hexdigest()))
(base/'negative-python/overlays.json').write_text(json.dumps(ledger,indent=2)+'\n')
