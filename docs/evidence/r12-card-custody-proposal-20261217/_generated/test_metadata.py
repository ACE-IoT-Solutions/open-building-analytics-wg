from pathlib import Path
import importlib.util,json,shutil,tempfile
O=Path(__file__).parent;P=Path('/tmp/oba-r12-admission-proposal-20261217')
s=importlib.util.spec_from_file_location('custody',O/'r12_card_custody.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
rows=json.loads((P/'proposal.json').read_text())['records'];n=0
with tempfile.TemporaryDirectory(prefix='oba-r12-custody-')as td:
 r=Path(td);e=r/m.EVIDENCE;e.mkdir(parents=True);shutil.copyfile(P/'proposal.json',e/'proposal.json')
 for side in ['before','proposed']:shutil.copytree(P/side,e/side)
 for row in rows:
  rel=row['path'];dest=r/rel;dest.parent.mkdir(parents=True,exist_ok=True)
  dest.write_bytes((P/'before'/rel).read_bytes());assert not m.preserves_metadata(r,rel,row['beforeSha256']);n+=1
  after=(P/'proposed'/rel).read_bytes();dest.write_bytes(after);assert m.preserves_metadata(r,rel,row['beforeSha256']);n+=1
  assert not m.preserves_metadata(r,rel,'0'*64);n+=1
  dest.write_bytes(after+b'\n');assert not m.preserves_metadata(r,rel,row['beforeSha256']);n+=1
  if rel.endswith('card.yaml'):
   d=json.loads(after);d['parameters'][0]['default']=999999;dest.write_text(json.dumps(d));assert not m.preserves_metadata(r,rel,row['beforeSha256']);n+=1
   d=json.loads(after);d['implementations']['sql']['notes']+=' foreign';dest.write_text(json.dumps(d));assert not m.preserves_metadata(r,rel,row['beforeSha256']);n+=1
  dest.write_bytes(after);w=e/'before'/rel;old=w.read_bytes();w.write_bytes(old+b' ');assert not m.preserves_metadata(r,rel,row['beforeSha256']);w.write_bytes(old);n+=1
  w=e/'proposed'/rel;old=w.read_bytes();w.write_bytes(old+b' ');assert not m.preserves_metadata(r,rel,row['beforeSha256']);w.write_bytes(old);n+=1
  dest.unlink();dest.symlink_to(w);assert not m.preserves_metadata(r,rel,row['beforeSha256']);dest.unlink();dest.write_bytes(after);n+=1
 assert not m.preserves_metadata(r,'rules/other/card.yaml','0'*64);n+=1
 b=(e/'proposal.json').read_bytes();(e/'proposal.json').write_bytes(b+b' ');assert not m.preserves_metadata(r,rows[0]['path'],rows[0]['beforeSha256']);n+=1
r={'scope':'SOURCE/metadata only: baseline,22 approved shadow postimages, protected SHA/witness/current science/foreign/alias mutation refusals','assertions':n,'nativeCalls':False,'firstMismatch':None}
(O/'test-receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
