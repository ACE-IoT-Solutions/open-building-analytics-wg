from pathlib import Path
from collections import Counter
import json,hashlib
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');O=Path('/tmp/oba-current-portal-catalog-peer-20261217')
read=lambda p:json.loads((R/p).read_bytes())
m=read('web/public/conformance.json');c=read('web/public/rules.json');mr={r['id']:r for r in m['rules']};cr={r['id']:r for r in c['rules']}
assert len(mr)==len(cr)==118 and set(mr)==set(cr)
counts=Counter()
for rid,row in cr.items():
 assert row['verification']==mr[rid]['languages'],rid
 expected=[lang for lang,cell in mr[rid]['languages'].items()if cell['status']=='verified']
 assert set(row['verifiedLanguages'])==set(expected),rid
 counts.update(expected)
assert dict(counts)=={'python':97,'rust':97,'r':79,'sql':37,'axon':59,'cdl':16},dict(counts)
aircx=[]
for cardpath in (R/'rules').rglob('card.yaml'):
 card=json.loads(cardpath.read_bytes());rid=card['id']
 generated=read('web/src/data/generated/rule-'+rid+'.json')
 public=read('web/public/rules/'+rid+'.json')
 assert public==card,rid
 for k,value in card.items():assert generated[k]==value,(rid,k)
 if card['family']=='aircx':
  aircx.append(rid)
  for lang in ['python','rust','r']:
   assert card['implementations'][lang]['status']=='implemented'
   assert mr[rid]['languages'][lang]['status']=='verified'
  for lang in ['sql','axon','cdl']:assert card['implementations'][lang]['status']=='not_implemented'
assert len(aircx)==17
paths=['web/tests/economizer-requirements.test.ts','web/public/rules.json','web/public/conformance.json','web/public/capabilities.json','web/public/catalog-provenance.json']
r={'decision':'SOURCE/GENERATED PARITY CLEAR, no frontend/native/browser execution','rules':118,'matrixToCatalogAllCellsExact':True,'verifiedCounts':dict(counts),'all118PublicCardsAndGeneratedCanonicalFieldsExact':True,'aircx17':'P/Rust/R implemented + verified in current matrix; SQL/Axon/CDL NIM. Draft/source/economizer limits unchanged.','testScope':'Adds R to current qualified native-language set and removes R from unavailable set. Explicit verified assertion is a current-corpus integration requirement, not a production coercion of stale/failing status. Runtime presentation still derives status from catalog.','pins':{p:hashlib.sha256((R/p).read_bytes()).hexdigest()for p in paths}}
(O/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
