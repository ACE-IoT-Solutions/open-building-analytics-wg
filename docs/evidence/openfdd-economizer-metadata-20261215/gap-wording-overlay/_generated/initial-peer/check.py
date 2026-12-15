import hashlib,json,pathlib,subprocess
R=pathlib.Path('/tmp/oba-economizer-six-metadata-20261215'); E=R/'docs/evidence/openfdd-economizer-metadata-20261215'; out={}; errors=[]
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=E/'_generated/owned-manifest.json'; assert h(m)=='d18fc7f9d8a113381c1a3b9582b52724197339be825a6543cc60c6b63b50c5f3'
pins=json.loads(m.read_text())['files'];out['ownedPins']=len(pins)
for pin in pins:
 if h(R/pin['path'])!=pin['sha256']:errors.append(pin['path'])
registry=R/'spec/profiles/openfdd-economizer-postgres-16b34032-v1/registry.json';assert h(registry)=='9d58ad2adef4ee764eb15c688cf20a9671d8b95e7f994b4bffad8f7cfabaf513'
before=json.loads((E/'editorial-registry-before.json').read_text());after=json.loads(registry.read_text())
for rule in before['rules']:
 for p in rule['parameters']:
  if p['name']=='econ1_damper_max':p['label']='Outdoor damper maximum command'
  if p['name']=='econ2_damper':p['label']='Outdoor damper open threshold'
assert before==after;out['editorialOnly']=True
base='bbd0256adb9ca2c35ba24fb800c21758c01526a8';paths=subprocess.check_output(['git','ls-tree','-r','--name-only',base,'rules'],cwd=R,text=True).splitlines();old=[p for p in paths if p.endswith('/card.yaml') or '/vectors/' in p];out['oldCards']=sum(p.endswith('/card.yaml') for p in old);out['oldVectors']=sum('/vectors/' in p for p in old);out['oldCases']=sum(p.endswith('/case.json') for p in old)
for p in old:
 b=subprocess.check_output(['git','show',base+':'+p],cwd=R)
 if b!=(R/p).read_bytes():errors.append('old:'+p)
cust=json.loads((E/'input-custody.json').read_text());out['adoptedCases']=len(cust['cases']); weather=0
for c in cust['cases']:
 a=c['authority'];v=R/c['adoptedVector']
 for name in ('case','input','expected'):
  if name in a: assert h(pathlib.Path(a[name]))==a[name+'Sha256']
 assert h(v/'expected.json')==a['expectedSha256']
 if 'inputSha256' in a:assert h(v/'input.csv')==a['inputSha256']
 if a.get('weatherSha256'):
  assert h(v/'weather.csv')==a['weatherSha256'];weather+=1
 for f in c['files']:assert h(R/f['path'])==f['sha256']
out['weatherExact']=weather
# Public downloads retain exact scientific fixture files.
n=0
for p in R.glob('rules/openfdd/econ-*/vectors/*/*'):
 if p.is_file():
  q=R/'web/public/vectors'/('openfdd.'+p.parents[2].name)/p.parent.name/p.name
  assert q.read_bytes()==p.read_bytes();n+=1
out['publicVectorFilesExact']=n;out['errors']=errors
print(json.dumps(out,indent=2));assert not errors
