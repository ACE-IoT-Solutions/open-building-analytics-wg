import hashlib,json,pathlib,subprocess,traceback,stat,os
base=pathlib.Path('/tmp/oba-zone3-first-saved-peer-20261218');out=base/'execution-first';out.mkdir(exist_ok=False)
actor=pathlib.Path('/tmp/oba-zone-three-canonical-qualification-actor-20261218-successor3');saved=pathlib.Path('/tmp/oba-zone-three-canonical-qualification-source5-first-20261218')
sha=lambda b:hashlib.sha256(b).hexdigest()
def snapshot():
 rows={};errors=[]
 for name in json.loads((actor/'PRECALL-INVENTORY.json').read_bytes()):
  p=pathlib.Path(name)
  try:
   s=p.lstat();r={'mode':stat.S_IMODE(s.st_mode),'kind':stat.S_IFMT(s.st_mode)}
   if p.is_symlink():
    r.update(target=os.readlink(p),resolved=str(p.resolve()))
    if p.is_file():r['targetSHA256']=sha(p.read_bytes())
   elif p.is_file():b=p.read_bytes();r.update(bytes=len(b),sha256=sha(b))
   rows[name]=r
  except BaseException:errors.append({'path':name,'traceback':traceback.format_exc()})
 return {'files':rows,'errors':errors}
def write(name,d):(out/name).write_text(json.dumps(d,indent=2)+'\n')
argv=['/tmp/oba-native-profiles-sql-portal-integration-20261216/.venv/bin/python','-I','-B','-c',"import sys; sys.path.insert(0,'/tmp/oba-zone3-first-saved-peer-20261218'); import review"]
write('before.json',{'argv':argv,'cwd':str(base),'reviewSources':{p.name:sha(p.read_bytes()) for p in base.glob('*.py')},'scope':'Trusted saved graphs only, no evaluator/Source/candidate imports or replay'})
write('runtime-before.json',snapshot());status='SETUP_FAILURE'
try:
 with (out/'stdout').open('xb') as stdout,(out/'stderr').open('xb') as stderr:
  r=subprocess.run(argv,cwd=base,stdout=stdout,stderr=stderr,check=False);status=r.returncode
finally:
 write('runtime-after.json',snapshot());write('terminal.json',{'exit':status})
print(json.dumps({'exit':status,'output':str(out)}))
