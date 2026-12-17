"""Read-only exact45 proposal review. No evaluator execution."""
from pathlib import Path
import json,hashlib,re,subprocess
from jsonschema import Draft202012Validator,RefResolver
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');P=Path('/tmp/oba-joint-r17-axon28-admission-plan-20261217');O=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def pairs(items):
 d={}
 for k,v in items:assert k not in d;d[k]=v
 return d
load=lambda b:json.loads(b,object_pairs_hook=pairs)
plan=load((P/'plan.json').read_bytes());schema=(R/'spec/rule-card.schema.json').read_bytes();assert sha(schema)==plan['schemaSha256']=='d419186d959312bcdbd6c86923f5c6adf7cbdd6de46f8c050825265f8f85196d'
sc=load(schema)
store={}
for path in (R/'spec').rglob('*.json'):
 doc=load(path.read_bytes())
 if isinstance(doc,dict) and '$id'in doc:store[doc['$id']]=doc
def no_remote(uri):raise AssertionError('Undeclared local schema '+uri)
validator=Draft202012Validator(sc,resolver=RefResolver(sc['$id'],sc,store=store,handlers={'https':no_remote,'http':no_remote}))
expected={(f'apar.r{i:02d}','axon')for i in range(1,29)}|{(load(p.read_bytes())['id'],'r')for p in (R/'rules/aircx').glob('*/card.yaml')}
assert len(expected)==len(plan['cards'])==45 and {(x['id'],x['language'])for x in plan['cards']}==expected
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();pins=[]
for row in plan['cards']:
 before=(P/'before'/row['path']).read_bytes();after=(P/'after'/row['path']).read_bytes();live=(R/row['path']).read_bytes()
 assert before==live and sha(before)==row['before']and sha(after)==row['after']
 a,b=load(before),load(after);assert a['id']==b['id']==row['id'];language=row['language']
 old,new=a['implementations'][language],b['implementations'][language]
 assert old.keys()==new.keys() and {k for k in old if old[k]!=new[k]}=={'status','path','notes'}
 assert old['status']=='not_implemented'and old['path']is None and new['status']=='implemented'
 assert new['path']==('packages/r/R/aircx-api.R'if language=='r'else'packages/axon/native/apar/api.axon')and (R/new['path']).is_file()
 assert new['expressible']is old['expressible']is True and new['reason']is old['reason']is None
 check=json.loads(json.dumps(a));check['implementations'][language]=new;assert check==b
 # Exact lexical preservation outside the selected capability object, including scientific number spelling.
 text=before.decode();target=after.decode();pattern=re.compile('"'+language+'"\\s*:\\s*(?={)');hits=list(pattern.finditer(text));assert len(hits)==1
 start=hits[0].end();_,end=json.JSONDecoder().raw_decode(text,start);newhits=list(pattern.finditer(target));assert len(newhits)==1
 newstart=newhits[0].end();_,newend=json.JSONDecoder().raw_decode(target,newstart)
 assert text[:start]+target[newstart:newend]+text[end:]==target
 validator.validate(a);validator.validate(b)
 pins.append({'id':row['id'],'language':language,'before':sha(before),'after':sha(after),'onlyStatusPathNotes':True,'allOtherRawBytesPreserved':True})
assert len(list((R/'rules').glob('*/*/card.yaml')))==plan['globalRuleCountUnchanged']==118
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head
out={'result':'CLEAR','scope':'read-only45 capability proposal, not native execution/admission','rootHead':head,'schemaSha256':sha(schema),'cards':45,'rAircx':17,'axonApar':28,'allBeforeBytesEqualCurrent':True,'allPostimagesSchemaValid':True,'onlyStatusPathNotesChanged':True,'otherScientificAndLanguageRawBytesIdentical':True,'catalogueCards':118,'planSha256':sha((P/'plan.json').read_bytes()),'pins':pins}
(O/'receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items()if k!='pins'}))
