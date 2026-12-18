"""Data-only schema/card checks; no implementation modules or evaluators imported."""
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import jsonschema
from referencing import Registry, Resource

ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
OUT=Path('/tmp/oba-source-sql-admission-proposal-20261218')
proposal=json.loads((OUT/'proposal.json').read_bytes())
old=json.loads(gzip.decompress((OUT/'schema-before.json.gz').read_bytes()))
new=json.loads(gzip.decompress((OUT/'schema-proposed.json.gz').read_bytes()))
jsonschema.Draft202012Validator.check_schema(old)
jsonschema.Draft202012Validator.check_schema(new)
def no_remote(uri):raise ValueError('Missing local schema: '+uri)
resources=[]
for path in (ROOT/'spec').glob('*.schema.json'):
    if path.name=='rule-card.schema.json':continue
    value=json.loads(path.read_bytes());resource=Resource.from_contents(value)
    resources.extend([(value.get('$id',path.name),resource),(path.name,resource)])
registry=Registry(retrieve=no_remote).with_resources(resources)
a=jsonschema.Draft202012Validator(old,registry=registry.with_resource(old['$id'],Resource.from_contents(old)))
b=jsonschema.Draft202012Validator(new,registry=registry.with_resource(new['$id'],Resource.from_contents(new)))
rows=proposal['cards']; assert len(rows)==12 and len({r['id'] for r in rows})==12
cards={}
for row in rows:
    before=(OUT/'before'/row['path']).read_bytes();after=(OUT/'after'/row['path']).read_bytes()
    assert hashlib.sha256(before).hexdigest()==row['before'] and hashlib.sha256(after).hexdigest()==row['proposed']
    i,j=row['beforeSpan'];k,l=row['afterSpan']
    assert before.decode()[:i]==after.decode()[:k] and before.decode()[j:]==after.decode()[l:]
    old_card,new_card=json.loads(before),json.loads(after)
    old_cap=deepcopy(old_card['implementations']['sql']);expected=deepcopy(old_cap)
    expected.update(status='implemented',path=row['queryPath'],notes=proposal['notes'])
    assert new_card['implementations']['sql']==expected
    old_card['implementations']['sql']=expected
    assert old_card==new_card
    a.validate(json.loads(before));b.validate(json.loads(before));b.validate(new_card)
    assert not a.is_valid(new_card)
    cards[row['id']]=new_card
catalog=0
for path in (ROOT/'rules').rglob('card.yaml'):
    card=json.loads(path.read_bytes())
    a.validate(card);b.validate(cards.get(card['id'],card));catalog+=1
assert catalog==121
mutations=0
for i,row in enumerate(rows):
    card=cards[row['id']]
    for key,value in [('path',rows[(i+1)%12]['queryPath']),('status','verified'),('notes',proposal['notes']+' changed'),('expressible',False),('reason','unknown')]:
        mutant=deepcopy(card);mutant['implementations']['sql'][key]=value
        assert not b.is_valid(mutant),(row['id'],key)
        mutations+=1
    mutant=deepcopy(card);mutant['id']='oba.sensor.flatline'
    assert not b.is_valid(mutant)
    mutations+=1
# Exact inverse review: only the three SQL alternatives, their new pairs and one reverse guard.
peeled=deepcopy(new)
for i in (2,3,5):
    peeled['allOf'][i]['then']['properties']['implementations']['properties']['sql']=deepcopy(old['allOf'][i]['then']['properties']['implementations']['properties']['sql'])
    del peeled['allOf'][i]['then']['allOf']
assert len(peeled['allOf'])==len(old['allOf'])+1
peeled['allOf'].pop()
assert peeled==old
receipt={'scope':'Unapplied metadata schema/card proposal only; no native or scientific calls','exactLexicalSqlOnlyCardPairs':len(rows),'catalogValidatedBeforeAndProposed':catalog,'negativeSchemaMutants':mutations,'exactWholeSchemaInverse':True,'schemaBefore':proposal['schemaBeforeCanonicalSha256'],'schemaProposed':proposal['schemaProposedCanonicalSha256'],'canonicalApplication':False}
with (OUT/'check-receipt.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt))
