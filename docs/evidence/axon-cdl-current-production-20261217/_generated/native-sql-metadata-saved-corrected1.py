import json
from pathlib import Path
B=Path(__file__).parent;R=B/'source';folder=B/'native-sql-metadata-first'
plan=json.loads((folder/'plan-before.json').read_bytes());ids=plan['ids']
stdout=(folder/'stdout.txt').read_text()
rows=json.loads(stdout.split('OBA_BEGIN\n',1)[1].split('\nOBA_END',1)[0])
with (folder/'actual-saved-corrected1.json').open('x') as f:json.dump(rows,f,indent=2)
assert len(rows)==95
expected=[]
for identity in ids:
 card=json.loads((R/f'rules/apar/{identity[-3:]}/card.yaml').read_bytes())
 before=json.loads((R/'docs/evidence/apar-sql-native-20261217/_generated/integration-proposal/card-preimages'/f'rules/apar/{identity[-3:]}/card.yaml').read_bytes())
 expected.extend([(identity,'current-inverse',before),(identity,'original-inverse',before),(identity,'current-full-preflight',card)])
for row,(identity,kind,value) in zip(rows[:84],expected,strict=True):assert row['identity']==identity and row['kind']==kind and row['actual']==value
for row in rows[84:]:
 assert row['actual']['accepted'] is False
 text=row['actual']['message'];p=text.index('OBA_APAR_ERROR:')+len('OBA_APAR_ERROR:');error=json.JSONDecoder().raw_decode(text[p:])[0]
 e=plan['refusalExpected'] if row['kind']=='forged-sql' else plan['unknownExpected'];assert error['code']==e['code'] and error['path']==e['path']
(folder/'receipt-corrected1.json').write_text(json.dumps(dict(passed=True,currentAndOriginalInversions=56,actualCurrentFullPreflights=28,foreignRefusals=6,unknownRefusals=5,scientificEvaluations=0,limits=plan['limits']),indent=2)+'\n');print('NATIVE METADATA95 PASS',flush=True)
