"""Preserve exact original independent authority members from immutable Git."""
import hashlib,json,subprocess
from pathlib import Path
B=Path(__file__).parent;R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');ledger=B/'root-source/docs/evidence/vpacc-sql-native-20261217/_generated/authority-before.json';raw=ledger.read_bytes();assert hashlib.sha256(raw).hexdigest()=='fe55d154a333cc38b9939e29203164180eaa11c35024e04413772c233ee122b1';v=json.loads(raw);out=B/'original-authority';out.mkdir();(out/'authority-before.json').write_bytes(raw)
for r in v['files']:
 body=subprocess.check_output(['git','show',v['sourceCommit']+':'+r['path']],cwd=R);assert len(body)==r['bytes'] and hashlib.sha256(body).hexdigest()==r['sha256'];p=out/r['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
with (B/'original-authority-freeze.json').open('x') as f:json.dump(dict(source=v['sourceCommit'],files=len(v['files']),ledgerSha256=hashlib.sha256(raw).hexdigest(),evaluatorsImported=False),f,indent=2)
print('ORIGINAL AUTHORITY',len(v['files']))
