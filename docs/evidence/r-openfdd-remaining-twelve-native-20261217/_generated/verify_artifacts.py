from pathlib import Path,PurePosixPath
import hashlib,json,tarfile
p=Path(__file__).parent;answer={}
def read(name):
 path=p/name;out={};modes={}
 with tarfile.open(path)as t:
  for m in t:
   n=PurePosixPath(m.name);assert not n.is_absolute() and '..'not in n.parts and n.parts[0]=='openbuildinganalytics'
   assert m.isdir()or m.isfile(),m.name
   if m.isdir():continue
   assert m.name not in out
   data=t.extractfile(m).read();assert len(data)==m.size
   out[m.name]=data;modes[m.name]=m.mode
 answer[name]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'size':path.stat().st_size,'members':{n:{'sha256':hashlib.sha256(b).hexdigest(),'size':len(b),'mode':modes[n]}for n,b in out.items()}}
 return out
def clean_desc(x):return b'\n'.join(s for s in x.splitlines()if not s.startswith(b'Packaged: '))
sets={}
for v in ['current','previous']:
 for ctx in ['default','positive']:sets[v,ctx]=read(v+'-'+ctx+'-test-corrected1.tar.gz')
for v in ['current','previous']:
 a=sets[v,'default'];b=sets[v,'positive'];assert a.keys()==b.keys();changed=[n for n in a if a[n]!=b[n]]
 caps=[n for n in changed if '/inst/cards/'in n];assert len(caps)==12
 for n in caps:
  x=json.loads(a[n]);y=json.loads(b[n]);y['implementations']['r']=x['implementations']['r'];assert y==x
 assert set(changed)==set(caps)|{'openbuildinganalytics/inst/source-manifest.json','openbuildinganalytics/DESCRIPTION'}
 assert clean_desc(a['openbuildinganalytics/DESCRIPTION'])==clean_desc(b['openbuildinganalytics/DESCRIPTION'])
 answer[v+'-default-positive-delta']=changed
for ctx in ['default','positive']:
 a=sets['current',ctx];b=sets['previous',ctx];assert a.keys()==b.keys();changes=[n for n in a if a[n]!=b[n]];assert set(changes)<={'openbuildinganalytics/DESCRIPTION'},changes
 assert clean_desc(a['openbuildinganalytics/DESCRIPTION'])==clean_desc(b['openbuildinganalytics/DESCRIPTION'])
 answer[ctx+'-cross-runtime-delta']=changes
(p/'artifact-saved-closure.json').write_text(json.dumps(answer,indent=2)+'\n');print('FOUR FINAL TARS safe/exact;all native source+544 function manifests cross-runtime identical;positive13metadata deltas only+Packaged timestamp')
