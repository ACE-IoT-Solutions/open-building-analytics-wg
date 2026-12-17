from pathlib import Path
import subprocess,json,hashlib,tarfile,io,shutil
repo=Path('/tmp/oba-apar-r-native-20261216');proof=Path(__file__).parent;base='c0f38430114d80ad85eb88279a04b824b60a981a'
assert shutil.disk_usage(proof).free>5*1024**3
allfiles={}
for line in subprocess.check_output(['git','ls-tree','-r',base],cwd=repo,text=True).splitlines():
 head,path=line.split('\t',1);mode,kind,blob=head.split();allfiles[path]=(mode,blob)
process=subprocess.Popen(['git','cat-file','--batch'],cwd=repo,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def gitdata(path):
 process.stdin.write((allfiles[path][1]+'\n').encode());process.stdin.flush();head=process.stdout.readline().decode().split();assert head[1]=='blob'
 raw=process.stdout.read(int(head[2]));assert process.stdout.read(1)==b'\n';return raw
def data(path):return (repo/path).read_bytes() if (repo/path).is_file() else gitdata(path)
selected={p for p in allfiles if p.startswith(('spec/','rules/','packages/r/','conformance/'))}
selected.update(str(p.relative_to(repo)) for p in (repo/'packages/r').rglob('*') if p.is_file())
for name in ['vpacc-rich-hand-contracts','vpacc-rich-supplement']:
 selected.update(p for p in allfiles if p.startswith('docs/evidence/'+name+'/_generated/') and p.endswith('.json'))
pins=json.loads(data('conformance/schedule_runtime_authority.json'));selected.update(pins)
unitary=json.loads(data('conformance/_generated/unitary_fcu_authority.json'))['pins'];selected.update(unitary)
scoped=json.loads(data('conformance/_generated/unitary_fcu_scoped_authority.json'));selected.update(scoped)
source=proof/'source';source.mkdir();manifest={};cards={}
for name in sorted(selected):
 raw=data(name)
 for table in [pins,unitary,scoped]:
  if name in table:assert hashlib.sha256(raw).hexdigest()==table[name],name
 path=source/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
 manifest[name]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
 if name.endswith('/card.yaml'):cards[name]=json.loads(raw)
process.stdin.close();process.wait();assert process.returncode==0
assert len(cards)==117
native={p:c for p,c in cards.items() if c['implementations']['r']['status'] in ['implemented','verified']}
assert len(native)==62
identities=[]
for path,card in native.items():
 if card['id'].startswith('vpacc.'):continue
 prefix=path.removesuffix('card.yaml')+'vectors/'
 for name in selected:
  if name.startswith(prefix) and name.endswith('/case.json'):
   case=json.loads((source/name).read_bytes());identities.append([card['id'],case['id']])
ledger=json.loads((source/'docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json').read_bytes())
for row in ledger:
 case=json.loads((source/row['sourceCase']).read_bytes());identities.append([case['vpaccBinding']['channel'],case['id']])
assert len(identities)==len({tuple(x) for x in identities})==1842
for name in ['rules/openfdd/oa-1/card.yaml','packages/r/inst/cards/openfdd.oa-1.json']:
 assert manifest[name]['sha256']=='9dd056d77773926c3b6e7d15df0db9a22792a35c4cad65282559b754bf993a07'
(proof/'input-manifest.json').write_text(json.dumps({'base':base,'files':manifest},indent=2)+'\n')
(source/'INPUT-SHA256SUMS').write_text(''.join(v['sha256']+'  '+name+'\n' for name,v in manifest.items()))
(proof/'expected-identities.json').write_text(json.dumps({'nativeIds':sorted(c['id'] for c in native.values()),'identities':sorted(identities)},indent=2)+'\n')
with tarfile.open(proof/'input-source.tar','x') as archive:
 for path in sorted(source.rglob('*')):
  if path.is_file():archive.add(path,arcname=str(path.relative_to(source)),recursive=False)
print(json.dumps({'base':base,'files':len(manifest),'payloadBytes':sum(x['bytes'] for x in manifest.values()),'catalog':len(cards),'native':len(native),'identities':len(identities)}))
