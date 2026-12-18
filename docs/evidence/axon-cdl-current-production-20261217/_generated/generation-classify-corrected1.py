"""Saved generated-data classification; no rerun/generation/native evaluation."""
import hashlib,json,re,difflib
from pathlib import Path
B=Path(__file__).parent;R=B/'source';O=B/'generation-actual';old=(O/'funcs.before.xeto').read_bytes();new=(O/'funcs.after.xeto').read_bytes()
left,right=old.decode().splitlines(keepends=True),new.decode().splitlines(keepends=True);assert len(left)==len(right)
# Axon literal's explicit null spelling, only outside JSON string tokens.
tokens=re.compile(r'"(?:\\.|[^"\\])*"|na\(\)')
def decode(line):
 value=json.JSONDecoder().raw_decode(line[line.index('axon: ')+6:])[0]
 normalized=tokens.sub(lambda m:'null' if m.group()=='na()' else m.group(),value)
 return json.loads(normalized)
rows=[]
for i,(a,b) in enumerate(zip(left,right,strict=True)):
 if a==b:continue
 assert a.lstrip().startswith('axon: ') and b.lstrip().startswith('axon: ')
 before,after=decode(a),decode(b);n=len(rows)+1;rid=f'apar.r{n:02}'
 assert before['id']==after['id']==rid and 'obaAparDeclared'+f'{n:02}' in ''.join(left[max(0,i-2):i])
 expected=json.loads((R/f'rules/apar/r{n:02}/card.yaml').read_bytes());assert after==expected
 oldcap,newcap=before['implementations']['sql'],after['implementations']['sql'];assert oldcap['status']=='not_implemented' and oldcap['path'] is None
 assert newcap['status']=='implemented' and newcap['path']==f'packages/sql/apar/rules/r{n:02}.sql'
 after['implementations']['sql']=oldcap;assert after==before
 fields=[k for k in newcap if newcap[k]!=oldcap[k]];assert set(fields)=={'path','status','notes'}
 rows.append(dict(id=rid,line=i+1,changedSQLFields=fields,allOtherDecodedFieldsExact=True))
assert len(rows)==28
(O/'generated.patch').write_text(''.join(difflib.unified_diff(left,right,fromfile='a/packages/axon/src/xeto/aceiot.oba/funcs.xeto',tofile='b/packages/axon/src/xeto/aceiot.oba/funcs.xeto')))
(O/'receipt-corrected1.json').write_text(json.dumps(dict(source='b73848631e598228e8ddcd7f28105f6008d68ae4',beforeSha256=hashlib.sha256(old).hexdigest(),afterSha256=hashlib.sha256(new).hexdigest(),changedDeclarations=rows,allOtherLinesByteExact=True,noNativeBuildOrEvaluation=True,initialCheckerSetup='Plain JSON decoder failed at Axon na() null spelling after actual generator exit0; old script/artifacts retained; this checker rewrites only outside-string na() tokens'),indent=2)+'\n');print('SAVED28 exact SQL metadata declarations PASS')
