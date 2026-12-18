import hashlib,json,os,subprocess,sys
from pathlib import Path
b=Path(__file__).parent;root=b/'context';python=root/'.normal-venv/bin/python';cli=Path('/tmp/oba-cw3-final-combined-sdk-20261217/used-oba-cli');rows=[]
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
def run(name,command,expected):
 with (b/(name+'.log')).open('wb') as log:p=subprocess.run(list(map(str,command)),cwd=b,env=env,stdout=log,stderr=subprocess.STDOUT)
 rows.append({'name':name,'command':list(map(str,command)),'exitCode':p.returncode});(b/'first-stages.json').write_text(json.dumps(rows,indent=2)+'\n');print(name,p.returncode,flush=True)
 if p.returncode:raise SystemExit(p.returncode)
 report=json.loads((b/(name+'.json')).read_bytes());assert len(report['results'])==expected and all(r['pass'] for r in report['results']),(name,len(report['results']))
run('python-normal',[python,'-I','-m','open_building_analytics.conformance','--out',b/'python-normal.json','--diagnostics-out',b/'python-normal-diagnostics.json'],3405)
run('rust-normal',[cli,'conformance','--fixture-root',root,'--out',b/'rust-normal.json'],3405)
profiles=[('szvav','oba-unitary-szvav-json-v1',253),('oa1','openfdd-minimum-oa-postgres-16b34032-v1',101),('chw1','openfdd-chw-low-dt-postgres-16b34032-v1',66)]
# Verify selected profile literal identifiers against the actual registry BEFORE calls.
registry=json.loads((root/'spec/evaluation-profiles/registry.json').read_bytes())['profiles']
for name,profile,count in profiles:assert profile in registry,(name,profile,list(registry))
for language in ['python','rust']:
 for name,profile,count in profiles:
  label=name+'-'+language
  command=[python,'-I',b/'profile-entry.py','--root',root,'--profile',profile,'--language',language,'--out',b/(label+'.json'),'--diagnostics-out',b/(label+'-captures.json')]
  if language=='rust':command+=['--rust-cli',cli]
  run(label,command,count)
(b/'used-runtime.json').write_text(json.dumps({'python':str(python),'cli':str(cli),'cliSha256':hashlib.sha256(cli.read_bytes()).hexdigest(),'sourceCommit':'da2f9cdfb5e700cfb0b09222ac65a23c8ea08c0c'},indent=2)+'\n')
