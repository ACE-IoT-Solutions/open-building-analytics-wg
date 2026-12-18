from pathlib import Path
import json,hashlib
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
rows=json.loads((root/'web/src/data/generated/crosswalk.json').read_bytes())
source=json.loads((root/'rules/crosswalk.yaml').read_bytes())
assert len(rows)==len(source)
for actual,original in zip(rows,source,strict=True):
 for k,v in original.items():
  if k!='externalVariants':assert actual[k]==v,k
 assert len(actual['externalVariants'])==len(original['externalVariants'])
 for a,b in zip(actual['externalVariants'],original['externalVariants'],strict=True):
  assert {k:v for k,v in a.items() if k not in {'cardAvailable','cardStatus','cardTitle'}}=={k:v for k,v in b.items() if k!='cardAvailable'}
print('every authored physical idea, membership, note, difference and pinned source link unchanged')
