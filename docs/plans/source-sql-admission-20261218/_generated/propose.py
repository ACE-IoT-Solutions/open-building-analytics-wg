"""Source-only lexical card/schema proposal; never writes the retained checkout."""
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path

ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
OUT=Path('/tmp/oba-source-sql-admission-proposal-20261218')
NOTES='Native retrospective SQL with source-profile semantics; production conformance evidence is reported separately.'
GROUPS={
    'economizerScreening':('economizer',tuple('econ-'+str(i) for i in range(1,7))),
    'resetTrim':('reset_trim',('reset-1','trim-1')),
    'scheduleRuntime':('schedule_runtime',('sched-1','sched-247','sched-motor-offhrs','short-cycle')),
}
PATHS={'openfdd.'+slug:'packages/sql/'+directory+'/rules/'+slug+'.sql' for directory,slugs in GROUPS.values() for slug in slugs}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(value):return sha(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)

def capability(raw,path):
    text=raw.decode()
    mark=text.index('"sql":',text.index('"implementations":'))+len('"sql":')
    a=mark
    while text[a].isspace():a+=1
    old,width=json.JSONDecoder().raw_decode(text[a:]);b=a+width
    card=json.loads(raw)
    assert old==card['implementations']['sql'] and old['status']=='not_implemented' and old['path'] is None
    new=dict(old,status='implemented',path=path,notes=NOTES)
    line=text[text.rfind('\n',0,a)+1:a]
    indent=len(line)-len(line.lstrip())
    replacement=('\n'+' '*indent).join(json.dumps(new,indent=2,ensure_ascii=True).splitlines())
    result=(text[:a]+replacement+text[b:]).encode()
    expected=deepcopy(card);expected['implementations']['sql']=new
    assert json.loads(result)==expected
    return result,[a,b],[a,a+len(replacement)]

rows=[]
for identifier,path in sorted(PATHS.items()):
    rel=Path('rules/openfdd')/identifier.removeprefix('openfdd.')/'card.yaml'
    raw=(ROOT/rel).read_bytes()
    after,before_span,after_span=capability(raw,path)
    save(OUT/'before'/rel,raw);save(OUT/'after'/rel,after)
    rows.append({'id':identifier,'path':rel.as_posix(),'queryPath':path,'before':sha(raw),'proposed':sha(after),'beforeSpan':before_span,'afterSpan':after_span})

raw=(ROOT/'spec/rule-card.schema.json').read_bytes();original=json.loads(raw)
assert canonical(original)=='2fb1e38212ea69d99fdfe5e312a523f64f680b97f80378c30b8efefb36f457b3'
proposed=deepcopy(original)
found=set();all_pairs=[]
for branch in proposed['allOf']:
    keys=branch.get('if',{}).get('properties',{}).get('pipeline',{}).get('required',[])
    if len(keys)!=1 or keys[0] not in GROUPS:continue
    group=keys[0];found.add(group);directory,slugs=GROUPS[group]
    identifiers=['openfdd.'+slug for slug in slugs]
    owner=branch['then']['properties']['implementations']['properties']
    assert owner['sql']=={'properties':{'status':{'const':'not_implemented'},'path':{'type':'null'}}}
    accepted={
        'oneOf':[
            {'properties':{'status':{'const':'not_implemented'},'path':{'type':'null'}},'required':['status','path']},
            {'properties':{'status':{'const':'implemented'},'path':{'enum':[PATHS[i] for i in identifiers]},'expressible':{'const':True},'reason':{'type':'null'},'notes':{'const':NOTES}},'required':['status','path','expressible','reason','notes']},
        ]
    }
    owner['sql']=accepted
    pairs=[]
    for identifier in identifiers:
        pair={
            'if':{'properties':{'id':{'const':identifier}},'required':['id']},
            'then':{'properties':{'pipeline':{'required':[group]},'implementations':{'properties':{'sql':{'properties':{'path':{'enum':[None,PATHS[identifier]]}}}}}}},
        }
        pairs.append(pair);all_pairs.append(deepcopy(pair))
    assert 'allOf' not in branch['then']
    branch['then']['allOf']=pairs
assert found==set(GROUPS)
proposed['allOf'].append({
    'if':{'properties':{'implementations':{'properties':{'sql':{'properties':{'path':{'type':'string','pattern':'^packages/sql/(economizer|reset_trim|schedule_runtime)/rules/'}},'required':['path']}},'required':['sql']}},'required':['implementations']},
    'then':{'properties':{'id':{'enum':sorted(PATHS)},'family':{'const':'openfdd'}},'required':['id','family','pipeline'],'allOf':all_pairs},
})
save(OUT/'schema-before.json.gz',gzip.compress(raw,mtime=0))
save(OUT/'schema-proposed.json.gz',gzip.compress((json.dumps(proposed,indent=2,ensure_ascii=False)+'\n').encode(),mtime=0))
proposal={'scope':'UNAPPLIED source-only twelve SQL capability/schema proposal','notes':NOTES,'cards':rows,'schemaBeforeSha256':sha(raw),'schemaBeforeCanonicalSha256':canonical(original),'schemaProposedCanonicalSha256':canonical(proposed),'originalAllOfCount':len(original['allOf']),'proposedAllOfCount':len(proposed['allOf']),'canonicalApplication':False,'scientificCalls':0}
save(OUT/'proposal.json',(json.dumps(proposal,indent=2)+'\n').encode())
print(json.dumps({k:v for k,v in proposal.items() if k!='cards'}))
