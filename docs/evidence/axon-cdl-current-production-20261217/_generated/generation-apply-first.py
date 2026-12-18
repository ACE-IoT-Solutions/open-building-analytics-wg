"""Authorized data-only maintained generator, exact28 SQL capability projection."""
import difflib,hashlib,json,os,subprocess
from pathlib import Path
B=Path(__file__).parent;R=B/'source';O=B/'generation-actual';O.mkdir();p=R/'packages/axon/src/xeto/aceiot.oba/funcs.xeto';old=p.read_bytes();(O/'funcs.before.xeto').write_bytes(old)
args=['/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python3.13',str(R/'packages/axon/harness/generate_lib.py'),'--repository',str(R)]
(O/'command.json').write_text(json.dumps(dict(argv=args,cwd=str(R)),indent=2)+'\n');env=dict(os.environ,OBA_REPOSITORY_ROOT=str(R))
with (O/'stdout-first.log').open('xb') as out,(O/'stderr-first.log').open('xb') as err:result=subprocess.run(args,cwd=R,env=env,stdout=out,stderr=err)
(O/'exit.json').write_text(json.dumps(dict(returncode=result.returncode)));assert result.returncode==0
new=p.read_bytes();(O/'funcs.after.xeto').write_bytes(new);assert new==(B/'generation-proposal/packages/axon/src/xeto/aceiot.oba/funcs.xeto').read_bytes()
left,right=old.decode().splitlines(keepends=True),new.decode().splitlines(keepends=True);assert len(left)==len(right);rows=[]
for i,(a,b) in enumerate(zip(left,right,strict=True)):
 if a==b:continue
 assert a.lstrip().startswith('axon: ') and b.lstrip().startswith('axon: ')
 decode=lambda x:json.loads(json.JSONDecoder().raw_decode(x[x.index('axon: ')+6:])[0])
 before,after=decode(a),decode(b);n=len(rows)+1;rid=f'apar.r{n:02}';assert before['id']==after['id']==rid and 'obaAparDeclared'+f'{n:02}' in ''.join(left[max(0,i-2):i])
 expected=json.loads((R/f'rules/apar/r{n:02}/card.yaml').read_bytes());assert after==expected
 oldcap,newcap=before['implementations']['sql'],after['implementations']['sql'];assert oldcap['status']=='not_implemented' and oldcap['path'] is None
 assert newcap['status']=='implemented' and newcap['path']==f'packages/sql/apar/rules/r{n:02}.sql'
 after['implementations']['sql']=oldcap;assert after==before
 fields=[k for k in newcap if newcap[k]!=oldcap[k]];assert set(fields)=={'path','status','notes'}
 rows.append(dict(id=rid,line=i+1,changedSQLFields=fields,allOtherDecodedFieldsExact=True))
assert len(rows)==28
(O/'generated.patch').write_text(''.join(difflib.unified_diff(left,right,fromfile='a/packages/axon/src/xeto/aceiot.oba/funcs.xeto',tofile='b/packages/axon/src/xeto/aceiot.oba/funcs.xeto')))
(O/'receipt.json').write_text(json.dumps(dict(source='b73848631e598228e8ddcd7f28105f6008d68ae4',file=str(p),beforeSha256=hashlib.sha256(old).hexdigest(),afterSha256=hashlib.sha256(new).hexdigest(),changedDeclarations=rows,allOtherLinesByteExact=True,noNativeBuildOrEvaluation=True),indent=2)+'\n');print('ACTUAL GENERATOR +28 exact SQL metadata-only declarations PASS')
