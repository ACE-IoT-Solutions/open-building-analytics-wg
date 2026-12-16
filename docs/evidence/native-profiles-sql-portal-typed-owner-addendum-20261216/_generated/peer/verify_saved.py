"""Reviewer-only saved artifact checks; no scientific implementation execution."""
from pathlib import Path
import gc,gzip,hashlib,importlib.util,json,struct
P=Path('/tmp/oba-szvav-typed-owner-proof-20261216')
O=Path(__file__).parent
A=Path('/tmp/oba-szvav-large-hand')
H=A/'docs/evidence/szvav-large-hand-authority-20261216'
def sha(b):return hashlib.sha256(b).hexdigest()
def exact(a,b,path='$'):
 if isinstance(a,bool) or isinstance(b,bool):assert type(a)is type(b) and a==b,(path,'bool')
 elif isinstance(a,(int,float)) and isinstance(b,(int,float)):
  assert struct.pack('>d',float(a))==struct.pack('>d',float(b)),(path,a,b)
 elif type(a)is not type(b):raise AssertionError((path,type(a),type(b)))
 elif isinstance(a,dict):
  assert a.keys()==b.keys(),(path,'keys')
  for k in a:exact(a[k],b[k],path+'/'+k)
 elif isinstance(a,list):
  assert len(a)==len(b),(path,'length')
  for i,(x,y) in enumerate(zip(a,b)):exact(x,y,path+'/'+str(i))
 else:assert a==b,(path,a,b)
def load(b):return json.loads(b,parse_int=float,parse_float=float)
for name in ('freeze.json','source-pins.json'):
 for pin in json.loads((H/name).read_text())['files']:
  assert sha((A/pin['path']).read_bytes())==pin['sha256'],pin['path']
spec=importlib.util.spec_from_file_location('hand',H/'expand.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
pins=json.loads((P/'large36/receipt.json').read_text())['records'];results=[]
for recipe in json.loads((H/'recipes.json').read_text())['recipes']:
 for n in (2000,100000):
  key=f"{recipe['id']}-{n}";pin=next(x for x in pins if x['recipe']==recipe['id'] and x['rows']==n)
  folder=P/'authority-large'/key
  request,expected=m.expand(recipe,n,0)
  request_raw=gzip.decompress((folder/'request.json.gz').read_bytes());assert sha(request_raw)==pin['requestSha256'];exact(request,load(request_raw));del request,request_raw
  expected_raw=gzip.decompress((folder/'expected.json.gz').read_bytes());exact(expected,load(expected_raw));del expected_raw
  raw=gzip.decompress((P/'large36'/(key+'.json.gz')).read_bytes());assert sha(raw)==pin['rawSha256']
  old=gzip.decompress((folder/'rust-cli.json.gz').read_bytes());assert raw==old.removesuffix(b'\n'),key
  exact(expected,load(raw));results.append({'case':key,'rawSha256':sha(raw),'bytes':len(raw),'completeIndependentHand':True,'old0381ExactBytes':True})
  del raw,old,expected;gc.collect();print('PASS',key,flush=True)
assert len(results)==36
(O/'saved-large-results.json').write_text(json.dumps({'cases':results,'firstMismatch':None,'kernelReplays':0},indent=2)+'\n')
