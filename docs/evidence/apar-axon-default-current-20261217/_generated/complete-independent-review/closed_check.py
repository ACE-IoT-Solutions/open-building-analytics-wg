"""Independent closed metadata/generator-source review. No Axon/native/evaluator calls."""
from pathlib import Path
import ast,hashlib,json,re,subprocess
P=Path('/tmp/oba-apar-axon-default-current-closed-20261217');S=P/'source';F=Path('/tmp/oba-apar-axon-default-current-first-20261217');R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');O=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest();read=lambda p:json.loads(p.read_bytes());HEAD='140fb2ce8cf627c36282aa4404be119e1e1e76c4'
added=read(P/'added98.json');assert len(added)==len({x['path']for x in added})==98
for row in added:
 old=subprocess.check_output(['git','show',HEAD+':'+row['path']],cwd=R);assert (S/row['path']).read_bytes()==old==(R/row['path']).read_bytes();assert sha(old)==row['sha256']and len(old)==row['bytes'];assert not(F/'source'/row['path']).exists()
for p,pin in read(F/'actual-build-artifacts.json').items():
 b=(S/'packages/axon'/p).read_bytes();assert b==(F/'source/packages/axon'/p).read_bytes()and sha(b)==pin['sha256']and len(b)==pin['bytes']
inputs=read(P/'closed-inputs.json');assert len(inputs['inputs'])==15045
for p,row in inputs['inputs'].items():b=(S/p).read_bytes();assert sha(b)==row['sha256']and len(b)==row['bytes']
relative='packages/axon/src/xeto/aceiot.oba/funcs.xeto';old=subprocess.check_output(['git','show',HEAD+':'+relative],cwd=R).decode();new=(S/relative).read_text();pattern=re.compile(r'(?ms)^  ([A-Za-z][A-Za-z0-9]*): Func <\n.*?^  > \{[^\n]*\}');a=list(pattern.finditer(old));b=list(pattern.finditer(new));assert len(a)==185 and len(b)==328
assert [m[1]for m in b[:185]]==[m[1]for m in a]and len({m[1]for m in b})==328
assert all(x[0]==y[0]for x,y in zip(a,b));assert old[:a[0].start()]==new[:b[0].start()]and old[a[-1].end():]==new[b[-1].end():]
for i in range(len(a)-1):assert old[a[i].end():a[i+1].start()]==new[b[i].end():b[i+1].start()]
appended={m[1]:m[0]for m in b[185:]};assert all(n.startswith('obaApar')for n in appended)
# Direct source parsing, not metadata generator or numerical function execution.
meta=S/'packages/axon/harness/apar_metadata.py';tree=ast.parse(meta.read_text());order=None
for n in tree.body:
 if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='ORDER'for t in n.targets):order=ast.literal_eval(n.value)
assert len(order)==14;handwritten=0
function=re.compile(r'^([A-Za-z][A-Za-z0-9]*):\s*\(([^)]*)\)\s*=>',re.M)
for name in order:
 text=(S/'packages/axon/native/apar'/(name+'.axon')).read_text();matches=list(function.finditer(text))
 for i,m in enumerate(matches):
  body=text[m.end():matches[i+1].start()if i+1<len(matches)else len(text)].strip();block=appended[m[1]];encoded=next(x.strip()[6:]for x in block.splitlines()if x.strip().startswith('axon: '));assert json.loads(encoded)==body
  params=[x.strip()+': Obj?'for x in m[2].split(',')if x.strip()];signature=', '.join(params+['returns: Obj?']);assert block.endswith('> { '+signature+' }');handwritten+=1
assert handwritten==54

def constant(block):
 value=json.loads(next(x.strip()[6:]for x in block.splitlines()if x.strip().startswith('axon: ')));out=[];i=0;quoted=False;escaped=False
 while i<len(value):
  ch=value[i]
  if quoted:
   out.append(ch)
   if escaped:escaped=False
   elif ch=='\\':escaped=True
   elif ch=='"':quoted=False
   i+=1
  elif ch=='"':quoted=True;out.append(ch);i+=1
  elif value.startswith('na()',i):out.append('null');i+=4
  else:out.append(ch);i+=1
 return json.loads(''.join(out).replace('\\$','$'))
authority=read(S/'packages/axon/native/apar/authority.json');assert sha((S/'packages/axon/native/apar/authority.json').read_bytes())=='d6a5cf7bb269ee232620b02c4941bb14696b55aa4747d7c6b6c7ccd5c859eee2'
for i in range(1,29):
 identity=f'apar.r{i:02d}';assert constant(appended[f'obaAparBaseline{i:02d}'])==authority['cards'][identity]
 assert constant(appended[f'obaAparDeclared{i:02d}'])==read(S/f'rules/apar/r{i:02d}/card.yaml')
 assert constant(appended[f'obaAparRecord{i:02d}'])==next(r for r in authority['registry']['rules']if r['cardId']==identity)
assert constant(appended['obaAparIds'])==list(authority['cards'])
# Existing dispatch/notes remain readable metadata plumbing, not source-math generation.
assert set(appended)-{m[1]for name in order for m in function.finditer((S/'packages/axon/native/apar'/(name+'.axon')).read_text())}=={'obaAparIds','obaAparAdmissionNotes',*(f'obaApar{kind}{i:02d}'for kind in ['Baseline','Declared','Record']for i in range(1,29)),*(f'obaApar{kind}'for kind in ['Baseline','Declared','Record'])}
out={'result':'closed metadata SOURCE CLEAR, not new producer approval','added98ExactFrozenGit':98,'closedInputPins':15045,'allFiveActualUsedArtifactsUnchanged':True,'rootGeneratedFunctions':185,'actualGeneratedFunctions':328,'old185HeaderGapsFooterByteExact':True,'appended143':{'handwrittenBodiesDirectSourceExact':54,'metadataDeclarations':89},'predictedClosedDigest':inputs['digest'],'sourceMathOrArtifactChanges':False,'normalProducerExecutedByPeer':False,'firstSparseReportPreserved':True}
(O/'closed-metadata-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
